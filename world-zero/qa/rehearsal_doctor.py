"""Read-only checks for a pristine extracted local ORIGINS rehearsal."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from uuid import UUID

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_private_rehearsal_save import CFG,WORLD,REGION,HEX
from private_rehearsal_policy import PACKS
from platform_bootstrap_doctor import read_level
from canonical_arrival import ARCHIVE

LIMIT={'early_path':('authenticated realm choice','class selection','starter issue',
                     'one real harvest and rejoin'), 'campaign':('earned canonical levels',
                     'native guardian encounter and result','campaign reward progression')}

def read(p,max_size):
    if p.is_symlink() or not p.is_file() or p.stat().st_size>max_size:
        raise ValueError('Missing, redirected or oversized input: '+p.name)
    return p.read_bytes()

def properties(blob):
    out={}
    for line in blob.decode('ascii').splitlines():
        line=line.strip()
        if not line or line.startswith(('#','!')):continue
        if not re.fullmatch(r'[a-z0-9-]+=[^\\]*',line):raise ValueError('Unrecognized server.properties line')
        key,value=line.split('=',1)
        if key in out:raise ValueError('Duplicate property: '+key)
        out[key]=value
    return out

def require_unopened(path):
    # Vanilla creates several of these before a player can ever connect.
    # Do not treat a previous boot (or prefilled operator/EULA state) as a
    # fresh extraction even when playerdata and scores are still absent.
    if (path/WORLD).is_symlink() or (path/WORLD/'data').is_symlink():
        raise ValueError('Fresh world must not redirect outside the rehearsal')
    boot_markers=(path/'eula.txt',path/'logs',path/'ops.json',path/'usercache.json',
                  path/WORLD/'session.lock',path/WORLD/'level.dat_old',
                  path/WORLD/'playerdata',path/WORLD/'data'/'scoreboard.dat')
    for marker in boot_markers:
        if marker.is_symlink() or marker.exists():
            raise ValueError('Choose a fresh, unopened rehearsal; found '+marker.relative_to(path).as_posix())


def validate_whitelist(entries):
    """This is local file-shape verification, not an authentication witness."""
    if type(entries) is not list:
        raise ValueError('Malformed whitelist')
    users=set()
    identifiers=set()
    for profile in entries:
        if type(profile) is not dict or set(profile)!={'name','uuid'}:
            raise ValueError('Whitelist entry must contain only a name and UUID')
        name,uid=profile['name'],profile['uuid']
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_]{1,16}',name):
            raise ValueError('Invalid whitelist profile name')
        try:
            ident=UUID(uid) if isinstance(uid,str) else None
        except ValueError:
            ident=None
        if ident is None or ident.int==0 or str(ident)!=uid:
            raise ValueError('Invalid whitelist profile UUID')
        normalized=name.casefold()
        if ident in identifiers or normalized in users:
            raise ValueError('Duplicate whitelist profile')
        identifiers.add(ident)
        users.add(normalized)
    return bool(entries)


def inspect(path):
    if path.is_symlink():raise ValueError('Path redirects outside the rehearsal')
    require_unopened(path)
    props=properties(read(path/'server.properties',50_000))
    for key in ('server-ip','online-mode','white-list','enforce-whitelist','enforce-secure-profile','level-name',
                'enable-rcon','enable-query','enable-command-block','gamemode','force-gamemode'):
        if props.get(key)!=CFG[key]:raise ValueError('Unexpected local or authentication setting: '+key)
    port=props.get('server-port','')
    if not port.isascii() or not port.isdecimal() or not 1024<=int(port)<=65535:
        raise ValueError('Expected an unprivileged local server port')
    early=json.loads(read(path/'Trial-Verification.json',100_000))
    terrain=json.loads(read(path/'Region-Preview-Verification.json',120_000))
    if (tuple(early.get('packs',[]))!=PACKS or early.get('verified_native_parser') is not True
            or early.get('all_default_gates_unarmed') is not True or early.get('region_sha256')!=terrain.get('sha256')
            or terrain.get('native_minecraft_decode') is not True):
        raise ValueError('The world and private runtime receipts do not match')
    w=path/WORLD
    packs=w/'datapacks'
    if w.is_symlink() or packs.is_symlink():
        raise ValueError('Choose the fresh extraction, not an existing or previously played world')
    if {p.name for p in packs.iterdir()}!=set(PACKS):
        raise ValueError('Unreviewed, missing or extra datapack')
    for p in PACKS:
        if sha256(read(packs/p,6_000_000)).hexdigest()!=early['pack_sha256'][p]:
            raise ValueError('Installed datapack differs from receipt: '+p)
    index=json.loads(read(path/'World-Region-SHA256.json',100_000))
    regions=index['regions']
    region_dir=w/'region'
    if (region_dir.is_symlink() or index['source_archive_sha256']!=terrain['sha256']
            or len(regions)!=terrain['region_files']
            or set(regions)!={'region/'+p.name for p in region_dir.iterdir()}):
        raise ValueError('The installed region inventory differs from the package')
    for name,digest in regions.items():
        if not REGION.fullmatch(name) or not HEX.fullmatch(digest) or sha256(read(w/name,12_000_000)).hexdigest()!=digest:
            raise ValueError('Installed region differs from the package')
    read_level(read(w/'level.dat',100_000),ARCHIVE,PACKS)
    whitelist=json.loads(read(path/'whitelist.json',64_000))
    whitelist_configured=validate_whitelist(whitelist)
    return {'fresh_local_layout':True,'address':f'127.0.0.1:{int(port)}','map_sha256':terrain['sha256'],
            'reviewed_packs':len(PACKS),'reviewed_region_files':len(regions),'whitelist_configured':whitelist_configured,
            'authenticated_join_tested':False,'native_combat_tested':False,'campaign_ready':False,
            'remaining':LIMIT}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fresh_rehearsal_root',type=Path)
    a=p.parse_args()
    try:print(json.dumps(inspect(a.fresh_rehearsal_root),indent=2))
    except (ValueError,OSError,KeyError,TypeError) as e:p.exit(1,f'Rehearsal not ready: {e}\n')
