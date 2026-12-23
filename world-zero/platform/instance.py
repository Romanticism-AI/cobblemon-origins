"""Prepare or inspect an isolated ORIGINS Java/Fabric test instance; never accept an EULA."""
from __future__ import annotations

import argparse
from hashlib import file_digest
import json
from pathlib import Path, PurePosixPath
import re
import shutil
from stat import S_ISLNK
import subprocess
import sys
import tempfile
from zipfile import BadZipFile, ZipFile

ROOT=Path(__file__).resolve().parent
LOCK=ROOT/'platform-lock.json'
BUILD='world-zero/datapacks'
PACK='ORIGINS-World-Zero-1.21.1.zip'
LIFECYCLE={'data/minecraft/tags/function/load.json','data/minecraft/tags/function/tick.json'}
TRUSTED_OVERRIDES=frozenset(('combat','economy','quests','dungeons','progression','moraine','moraine_intake'))
ADDON_NAMESPACES=r'(?:origins_[a-z0-9_]+|stillwing_economy)'
ADDON_METADATA=frozenset(('origins-frostpine-geometry.json',))
MARKER='.origins-test-instance.json'
COBBLEMON={'enableSpawning':False,'playerDamagePokemon':True,'maxPokemonLevel':10}
REQUIRED_PROPERTIES={
    'level-name':'world-zero',
    'level-type':'origins_zero:void',
    'gamemode':'spectator',
    'force-gamemode':'false',
    'server-ip':'127.0.0.1',
    'online-mode':'true',
    'white-list':'true',
    'enforce-whitelist':'true',
    'enforce-secure-profile':'true',
    'enable-rcon':'false',
    'enable-query':'false',
    'enable-command-block':'false',
    'pvp':'false',
    'max-players':'8',
    'difficulty':'normal',
    'view-distance':'6',
    'simulation-distance':'5',
}

class Invalid(ValueError):
    pass

def lock():
    return json.loads(LOCK.read_text(encoding='utf-8'))

def digest(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()

def prop_string(data):
    return ''.join(f'{k}={str(v).replace(":",chr(92)+":")}\n' for k,v in data.items())

def parse_properties(text):
    items={}
    for raw in text.splitlines():
        line=raw.strip()
        if not line or line[0] in '#!': continue
        if '=' not in line:raise Invalid('Expected KEY=VALUE property')
        k,v=line.split('=',1)
        if k.strip() in items:raise Invalid('Duplicate property '+k.strip())
        items[k.strip()]=v.strip().replace(r'\:',':')
    return items

def strict_json(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise Invalid(f'Duplicate JSON key {k}')
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique)

def verify_dependencies(directory,manifest):
    actual={}
    for artifact in manifest['artifacts']:
        rel=artifact['file']; p=directory/rel
        if not p.is_file():
            raise Invalid(f'Missing {rel}; source: {artifact["source"]}')
        d=digest(p)
        if d!=artifact['sha256']: raise Invalid(f'{rel}: fail SHA-256; expected {artifact["sha256"]}, received {d}')
        with ZipFile(p) as z:
            if 'id' in artifact:
                mod=strict_json(z.read('fabric.mod.json'))
                if (mod.get('id'),mod.get('version'))!=(artifact['id'],artifact['version']):
                    raise Invalid(f'{rel}: manifest version mismatch')
            else:
                prop=parse_properties(z.read('install.properties').decode('utf-8'))
                meta=z.read('META-INF/MANIFEST.MF').decode('utf-8')
                if prop.get('game-version')!=manifest['minecraft'] or prop.get('fabric-loader-version')!=manifest['fabric_loader']:
                    raise Invalid('Fabric launcher game/loader mismatch')
                if 'Implementation-Version: '+manifest['fabric_installer'] not in meta:
                    raise Invalid('Fabric installer mismatch')
        actual[rel]=d
    return actual

def zip_paths(z):
    seen=set()
    total=0
    for entry in z.infolist():
        v=entry.filename
        total+=entry.file_size
        if (entry.file_size>64_000_000 or total>400_000_000 or S_ISLNK(entry.external_attr>>16)
                or '\\' in v or v.startswith('/') or '..' in v.split('/') or v in seen):
            raise Invalid('Unsafe, excessive or duplicate pack entry')
        seen.add(v)
    return frozenset(n for n in seen if not n.endswith('/'))

def verified_pack(path, *, addon=False, existing=frozenset()):
    if not path.is_file() or not re.fullmatch(r'[A-Za-z0-9._-]{1,116}\.zip',path.name):
        raise Invalid('Pack must exist and use a plain .zip filename')
    with ZipFile(path) as z:
        names=zip_paths(z)
        if strict_json(z.read('pack.mcmeta')).get('pack',{}).get('pack_format')!=48:
            raise Invalid(f'{path.name}: expected pack format 48 for Java 1.21.1')
        if z.testzip() is not None:
            raise Invalid(f'{path.name}: archive CRC failure')
        if not addon:
            paths={
                'data/origins_zero/worldgen/world_preset/void.json',
                'data/origins_zero/function/admin/build.mcfunction',
                'data/origins_zero/function/realm/articuno/travel.mcfunction',
                'data/origins_zero/function/realm/zapdos/pick.mcfunction',
                'data/origins_zero/function/realm/moltres/pick.mcfunction',
            }
            if not paths<=names:raise Invalid('Use raw authored World Zero datapack, not installer wrapper or legacy world')
            anchor=z.read('data/origins_zero/function/realm/articuno/travel.mcfunction').decode()
            if 'spawnpoint @s 158 112 116 -108' not in anchor or 'teleport @s 158.5 112 116.5 -108 -10' not in anchor:
                raise Invalid('Unexpected Stillwing first arrival anchor')
            for realm in ('zapdos','moltres'):
                p=z.read(f'data/origins_zero/function/realm/{realm}/pick.mcfunction').decode()
                if re.search(r'\b(?:teleport|tp|spawnpoint)\b',p):
                    raise Invalid(f'Unbuilt kingdom {realm} is selectable')
        else:
            if (names & existing)-LIFECYCLE-{'pack.mcmeta','pack.png'}:
                raise Invalid(f'{path.name}: addon shadows an already installed file')
            for name in names:
                parts=PurePosixPath(name).parts
                if name in {'pack.mcmeta','pack.png'}:continue
                if name in ADDON_METADATA:
                    if not isinstance(strict_json(z.read(name)),dict):raise Invalid(f'{path.name}: malformed authored metadata')
                    continue
                if len(parts)<4 or parts[0]!='data':raise Invalid(f'{path.name}: outside datapack data tree')
                if name in LIFECYCLE:
                    d=strict_json(z.read(name))
                    if d.get('replace',False) or not isinstance(d.get('values'),list) or not all(
                            isinstance(x,str) and re.fullmatch(ADDON_NAMESPACES+r':[a-z0-9_/.-]+',x)
                            for x in d['values']):
                        raise Invalid(f'{path.name}: addon {name} must append only ORIGINS module functions')
                    continue
                if 'worldgen' in parts or parts[1] in ('minecraft','cobblemon','origins'):
                    raise Invalid(f'{path.name}: worldgen or external/legacy namespace override refused')
                if parts[1]=='origins_zero':
                    index=4 if parts[2]=='tags' else 3
                    matched=len(parts)>index and any(
                        parts[index]==prefix or (len(parts)==index+1 and parts[index].startswith(prefix+'_'))
                        for prefix in TRUSTED_OVERRIDES)
                    if not matched:
                        raise Invalid(f'{path.name}: outside the origins_zero module prefixes')
                if not re.fullmatch(ADDON_NAMESPACES,parts[1]):
                    raise Invalid(f'{path.name}: use an isolated approved module namespace')
        return names

def file_safely(root,rel):
    relative=PurePosixPath(rel)
    if relative.is_absolute() or '..' in relative.parts:
        raise Invalid(f'Invalid relative instance path: {rel}')
    current=root
    for part in relative.parts:
        current=current/part
        if current.is_symlink():raise Invalid(f'Refusing symlink in instance path: {rel}')
    return current

def setup(instance,datapack,dependency_dir,addons=(),port=25565):
    manifest=lock()
    if instance.exists() or instance.is_symlink(): raise Invalid('Instance directory must not exist; no existing saves are modified')
    if not 1024<=port<=65535: raise Invalid('Use an unprivileged loopback port (1024..65535)')
    if not instance.parent.is_dir():raise Invalid('Create the parent directory first')
    installed=verify_dependencies(dependency_dir,manifest)
    occupied=verified_pack(datapack)
    selected=[(PACK,datapack)]
    names={PACK}
    for p in addons:
        if p.name in names:raise Invalid('Repeated datapack filename')
        occupied=occupied | verified_pack(p,addon=True,existing=occupied)
        selected.append((p.name,p))
        names.add(p.name)
    template={**REQUIRED_PROPERTIES,'server-port':str(port),
              'initial-enabled-packs':','.join(['vanilla',*('file/'+n for n,_ in selected)])}
    state={
        'schema':1,'scope':'isolated-loopback-test','platform_lock_sha256':digest(LOCK),
        'server_port':port,'packs':{n:digest(p) for n,p in selected},'dependencies':installed,
    }
    with tempfile.TemporaryDirectory(prefix='owz-prepare-',dir=instance.parent) as td:
        staged=Path(td)/'instance'
        staged.mkdir()
        for rel in installed:
            to=staged/rel;to.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(dependency_dir/rel,to)
            if digest(to)!=installed[rel]:raise Invalid(f'{rel} changed while copying')
        (staged/BUILD).mkdir(parents=True)
        for n,p in selected:
            to=staged/BUILD/n;shutil.copyfile(p,to)
            if digest(to)!=state['packs'][n]:raise Invalid(f'{n} changed while copying')
        (staged/'config/cobblemon').mkdir(parents=True)
        (staged/'config/cobblemon/main.json').write_text(json.dumps(COBBLEMON,indent=2)+'\n',encoding='utf-8')
        (staged/'server.properties').write_text(prop_string(template),encoding='utf-8')
        (staged/MARKER).write_text(json.dumps(state,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        if instance.exists() or instance.is_symlink():raise Invalid('Instance appeared during preflight')
        staged.rename(instance)
    return state

def inspect_instance(root):
    if root.is_symlink() or not root.is_dir():raise Invalid('Use a real prepared test directory')
    s=strict_json(file_safely(root,MARKER).read_text(encoding='utf-8'))
    if (s.get('scope')!='isolated-loopback-test' or s.get('schema')!=1
          or s.get('platform_lock_sha256')!=digest(LOCK)):
        raise Invalid('Missing or outdated World Zero test marker')
    if s.get('dependencies')!={a['file']:a['sha256'] for a in lock()['artifacts']}:
        raise Invalid('Changed runtime dependency manifest')
    mods=sorted(p.name for p in file_safely(root,'mods').iterdir() if p.is_file() or p.is_dir() or p.is_symlink())
    expected=sorted(Path(x).name for x in s['dependencies'] if x.startswith('mods/'))
    if mods!=expected:raise Invalid('Unexpected mod, directory or alias in mods/')
    for n,d in s['dependencies'].items():
        if digest(file_safely(root,n))!=d:raise Invalid(f'Runtime changed: {n}')
    active_packs={p.name for p in file_safely(root,BUILD).iterdir()}
    if active_packs!=set(s['packs']):raise Invalid('Unpinned content in world-zero/datapacks')
    for n,d in s['packs'].items():
        if digest(file_safely(root,BUILD+'/'+n))!=d:raise Invalid(f'Datapack changed: {n}')
    p=parse_properties(file_safely(root,'server.properties').read_text(encoding='utf-8'))
    if any(p.get(k)!=v for k,v in REQUIRED_PROPERTIES.items()) or p.get('server-port')!=str(s['server_port']):
        raise Invalid('Isolation, loader mode or expected port changed in server.properties')
    seen=p.get('initial-enabled-packs','').split(',')
    if not seen or seen[:2]!=['vanilla','file/'+PACK] or set(seen)!={'vanilla',*('file/'+n for n in s['packs'])}:
        raise Invalid('Unexpected initial datapack order or set')
    c=strict_json(file_safely(root,'config/cobblemon/main.json').read_text(encoding='utf-8'))
    if any(type(c.get(k)) is not type(v) or c.get(k)!=v for k,v in COBBLEMON.items()):
        raise Invalid('Cobblemon authored spawn/attack/level cap configuration was changed')
    return s

def accepted_eula(text):
    return parse_properties(text).get('eula','').lower()=='true'

def start(root, java='java', memory=4096, *, dry_run=False):
    state=inspect_instance(root)
    if not 2048<=memory<=8192:raise Invalid('Choose 2048–8192 MiB for this local stack')
    exe=shutil.which(java)
    if not exe:raise Invalid('Java 21 executable is missing')
    exe=str(Path(exe).resolve())
    out=subprocess.run([exe,'-version'],capture_output=True,text=True,timeout=15,check=True)
    if not re.search(r'\bversion\s+"21(?:\.|")',out.stderr+out.stdout):
        raise Invalid('This test profile requires Java 21 exactly')
    args=[exe,'-Xms1024M',f'-Xmx{memory}M','-jar','fabric-server.jar','nogui']
    eula=file_safely(root,'eula.txt')
    accepted=eula.is_file() and accepted_eula(eula.read_text(encoding='utf-8'))
    if dry_run:
        return dict(checked_dependencies=True,checked_datapacks=True,command=args,eula=accepted,
                    minecraft_server_booted=False,minecraft_client_joined=False,cwd=str(root),port=state['server_port'])
    if not accepted:raise Invalid('Runtime blocked: this test instance lacks an already accepted EULA. Nothing is started or edited.')
    return subprocess.call(args,cwd=root)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    prep=sub.add_parser('prepare',help='Create a new local test instance')
    prep.add_argument('--instance',required=True,type=Path)
    prep.add_argument('--datapack',required=True,type=Path)
    prep.add_argument('--dependencies',required=True,type=Path)
    prep.add_argument('--addon-pack',action='append',default=[],type=Path)
    prep.add_argument('--port',type=int,default=25565)
    verify=sub.add_parser('verify',help='Check the recorded instance without running it')
    verify.add_argument('--instance',required=True,type=Path)
    run=sub.add_parser('start',help='Run an already authorized isolated instance')
    run.add_argument('--instance',required=True,type=Path)
    run.add_argument('--java',default='java')
    run.add_argument('--memory-mib',type=int,default=4096)
    run.add_argument('--dry-run',action='store_true')
    args=p.parse_args()
    try:
        if args.cmd=='prepare': r=setup(args.instance,args.datapack,args.dependencies,args.addon_pack,args.port)
        elif args.cmd=='verify': r=inspect_instance(args.instance)
        else:r=start(args.instance,args.java,args.memory_mib,dry_run=args.dry_run)
        if isinstance(r,int):return r
        print(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True))
        return 0
    except (BadZipFile, OSError, KeyError, ValueError, subprocess.SubprocessError) as e:
        p.exit(2,f'ORIGINS platform: {e}\n')

if __name__=='__main__': sys.exit(main())
