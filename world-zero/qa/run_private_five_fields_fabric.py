"""Owned online-authenticated, empty-whitelist Fabric compatibility only."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
from tempfile import TemporaryDirectory

from stage_private_five_fields_fabric import (WORLD, MARKER, POLICY, JAVA, CONFIG, SOURCE, GEO,
    LEVEL, REGIONS, CACHE, exact, identity, need, properties, dump, sha)
from run_alpha_onboarding_headless import Console, ALL, ABSENT_OBJECTIVE

PIN='a185f2b19697855171f28cafd5967def1699c0f652030d985a913c3fa8726fad'
READY=re.compile(r'\bDone \([\d.]+s\)!')
PACK=re.compile(r'\[file/([^\]]+?\.zip) \(world\)\]')
ERR=re.compile(r'failed to (?:load|parse).*?(?:function|data ?pack)|(?:function|data ?pack).*?failed to (?:load|parse)|'
               r"couldn't load data pack|unknown registry key",re.I)
BORDER=re.compile(r'world border is currently ([\d,]+) block(?:s|\(s\))? wide',re.I)
EXPECTED_BORDER=59999968

@dataclass(frozen=True)
class Scope:
    marker: str
    pin: str
    geometry: str
    rounds: int
    result_schema: str
    other_marker: str

FIVE_SCOPE=Scope(MARKER,PIN,GEO,2,'origins/private-five-fields-fabric-sealed/1','Six-Field-Fabric-Preflight.json')

def tree(folder):
    return {p.name:sha(p.read_bytes()) for p in folder.iterdir() if p.is_file()}

def no_players(root):
    folder=root/WORLD/'playerdata'
    need(not folder.exists() or not any(folder.iterdir()),'unexpected player save exists')
    for n in ('ops.json','whitelist.json'):
        need(json.loads((root/n).read_text())==[],'unexpected admission or op change')

def compare_stage(root,cache,scope=FIVE_SCOPE):
    need(root.resolve()==root.absolute() and not any(p.is_symlink() for p in root.rglob('*')),
         'unsafe staged fixture path or link')
    need((root/scope.marker).is_file() and not (root/scope.other_marker).exists(),'wrong sealed Fabric staging scope')
    receipt=json.loads(exact(root/scope.marker,scope.pin))
    need(receipt['geometrySha256']==scope.geometry and receipt['sourceZipSha256']==SOURCE and
         receipt['serverStarted'] is False and receipt['eulaAccepted'] is False, 'not exact sealed dry stage')
    need(sha((root/WORLD/'level.dat').read_bytes())==LEVEL,'unexpected pre-launch level state')
    need(tree(root/WORLD/'region')=={n.split('/')[-1]:v for n,v in receipt['regionHashes'].items()},'pre-launch native region digest mismatch')
    need(tree(root/WORLD/'datapacks')==receipt['canonicalPacks'],'unexpected pack additions, losses or mutation')
    hashes=json.loads(exact(cache/'fabric-cache-receipt.json',CACHE))['sources']
    for n,row in hashes.items():exact(root/n,row['sha256'])
    need(tree(root/'mods')=={Path(n).name:r['sha256'] for n,r in hashes.items() if n.startswith('mods/')}, 'extra mods are prohibited')
    exact(root/'config/cobblemon/main.json',CONFIG)
    need(dict(properties(root/'server.properties'))==dict(properties(root/'server.properties.example')) and
         all(properties(root/'server.properties').get(k)==v for k,v in POLICY.items()),'unsafe staged network or policy')
    need(not any((root/n).exists() for n in ('eula.txt','logs','server.jar',WORLD+'/session.lock')),
         'stage previously booted or not exclusively Fabric')
    no_players(root)
    return receipt

def normalized_border(d):
    d=d['border']
    return (d.get('BorderCenterX',0),d.get('BorderCenterZ',0),d.get('BorderSize',EXPECTED_BORDER),
            d.get('BorderSizeLerpTarget',EXPECTED_BORDER),d.get('BorderSizeLerpTime',0))

def compare_after(root,receipt,port):
    p=properties(root/'server.properties')
    need(all(p.get(k)==(str(port) if k=='server-port' else v) for k,v in POLICY.items()) and
         p.get('difficulty')=='peaceful','closed listening or world difficulty policy changed')
    need(tree(root/WORLD/'datapacks')==receipt['canonicalPacks'],'pack changed at runtime')
    no_players(root)
    before=receipt['worldIdentity']
    after=identity((root/WORLD/'level.dat').read_bytes())
    for k in before.keys()-{'GameRules','border'}:
        need(before[k]==after[k],'immutable world identity changed: '+k)
    need(all(after['GameRules'].get(k)==v for k,v in before['GameRules'].items()),'protected game rule changed')
    need(normalized_border(before)==normalized_border(after),'world boundary changed')
    return {'worldIdentityPreserved':True,'worldBorder':normalized_border(after),'canonicalPacksUnchanged':True}

def witness_commands(plan):
    """Exact stdout nonce may only be emitted by loaded/Block guards."""
    result={}
    for n,d in plan.items():
        x,y,z=d['anchor']
        chunk=d['chunk']
        need(chunk==[x//16,z//16],'incorrect witness chunk ticket')
        clauses=f'if loaded {x} {y} {z} '
        for a,b,c,m in d['blocks']:
            need([a//16,c//16]==chunk and re.fullmatch('minecraft:[a-z0-9_]+',m),'unsafe or cross-chunk witness')
            clauses+=f'if block {a} {b} {c} {m} '
        result[n]=(tuple(chunk),clauses.strip())
    return result

def check_loaded(c,plan):
    entries=witness_commands(plan)
    original=c.forced()
    need(not original,'fixture contained pre-existing operator force-load tickets')
    result={}
    for cx,cz in sorted({where for where,_ in entries.values()}):
        x,z=cx*16,cz*16
        try:
            c.send(f'execute in minecraft:overworld run forceload add {x} {z}')
            need(c.forced()=={(cx,cz)},'temporary witness chunk ticket did not register alone')
            for n,(where,clauses) in entries.items():
                if where!=(cx,cz):continue
                c.assert_when(clauses,label=n,wait_for_chunk=True)
                c.assert_when('unless entity @e[type=cobblemon:pokemon] unless entity @a',
                              label='no wild Pokemon or players on loaded witness chunk')
                result[n]=dict(plan[n],loadedAndExact=True)
        finally:
            c.send(f'execute in minecraft:overworld run forceload remove {x} {z}')
            need(not c.forced(),'verification leaked a temporary force-load ticket')
    need(set(result)==set(plan),'incomplete loaded witness set')
    return result

def closed_gate_matrix(console):
    actual={f'{who}/{obj}':console.score(who,obj) for who,obj in ALL}
    for who,obj in ALL:
        name=f'{who}/{obj}'
        value=actual[name]
        if (who,obj) in ABSENT_OBJECTIVE:
            need(value is None,'disabled optional adapter unexpectedly registered: '+name)
        elif name=='#skinning/owrp_gate':
            # Original pinned load function seeds this flag to zero on reload.
            # Initial no-score and explicit zero both mean disabled, not armed.
            need(value is None or value==0,'Skinning gate unexpectedly armed')
        else:
            need(value==0,'gate unexpectedly armed: '+name)
    return actual

def run_once(root,java,receipt,log):
    proc=subprocess.Popen([java,'-Xms512m','-Xmx3100m','-jar','fabric-server.jar','nogui'],cwd=root,
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',bufsize=1)
    console=Console(proc)
    try:
        console.wait(lambda l:READY.search(l),'exact private Fabric startup',150)
        need(any('Loading Minecraft 1.21.1 with Fabric Loader 0.20.1' in l for l in console.lines)
             and any(re.search(r'- cobblemon 1\.8\.4\b',l) for l in console.lines)
             and any(re.search(r'- fabric-api 0\.116\.19\+1\.21\.1\b',l) for l in console.lines),
             'exact native Minecraft, Fabric, API or Cobblemon versions not observed')
        console.send('datapack list enabled')
        packs=console.wait(lambda l:'enabled:' in l and '[vanilla' in l,'listing active canonical packs')
        active=PACK.findall(packs)
        need(len(active)==18 and set(active)==set(receipt['canonicalPacks'])
             and '[fabric (Fabric mod)]' in packs and '[cobblemon (Fabric mod)]' in packs,
             'unexpected active packs or missing runtime registry')
        console.empty()
        gates=closed_gate_matrix(console)
        console.send('worldborder get')
        size=console.wait(lambda l:BORDER.search(l),'unchanged world border')
        need(int(BORDER.search(size)[1].replace(',',''))==EXPECTED_BORDER,'runtime border size changed')
        witnesses=check_loaded(console,receipt['signedWitnesses'])
        need(closed_gate_matrix(console)==gates,'a zero-user gate changed during checks')
        console.empty()
        console.send('save-all flush')
        console.wait(lambda l:'Saved the game' in l,'clean save flush',45)
        console.send('stop')
        console.wait(lambda l:'All dimensions are saved' in l,'all-dimension shutdown save',45)
        need(proc.wait(timeout=20)==0,'nonzero Fabric shutdown')
        console.reader.join(timeout=3)
        need(not any('joined the game' in l or ERR.search(l) for l in console.lines),'unexpected player or pack loader rejection')
        return dict(gates=gates,loadedWitnesses=witnesses,noLeakedChunkTickets=True,
                    enrolledClients=0,actualEnabledCanonicalPacks=sorted(active),allDimensionsSaved=True,cleanExit=True)
    finally:
        if proc.poll() is None:
            try:
                console.send('stop')
                proc.wait(timeout=20)
            except (OSError,ValueError,subprocess.TimeoutExpired):
                if proc.poll() is None:proc.kill();proc.wait(timeout=10)
        console.reader.join(timeout=3)
        with log.open('x') as f:f.writelines(console.lines)

def launch(stage,cache,java,report,log_dir,scope=FIVE_SCOPE):
    exact(java,JAVA)
    receipt=compare_stage(stage,cache,scope)
    need(log_dir.is_dir() and not log_dir.is_symlink() and not any((log_dir/n).exists()
         for n in (f'fabric-start-{i}.log' for i in range(1,scope.rounds+1))) and not report.exists() and not report.is_symlink(),
         'choose a new exact receipt and console log pair')
    with TemporaryDirectory(prefix='origins-five-fields-sealed-') as temp:
        root=Path(temp)/'fixture'
        shutil.copytree(stage,root)
        need(compare_stage(root,cache,scope)==receipt,'new isolated runtime copy differs')
        with socket.socket() as s:
            s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        p=root/'server.properties'
        p.write_text(p.read_text().replace('server-port=25565\n',f'server-port={port}\n')+'difficulty=peaceful\n')
        eula=root/'eula.txt'
        with eula.open('x') as f:f.write('eula=true\n')
        try:
            rounds=[]
            for i in range(1,scope.rounds+1):
                round=run_once(root,str(java.resolve()),receipt,log_dir/f'fabric-start-{i}.log')
                round.update(compare_after(root,receipt,port))
                rounds.append(round)
        finally:
            eula.unlink(missing_ok=True)
    need(compare_stage(stage,cache,scope)==receipt,'pristine staged source changed')
    final=dict(schema=scope.result_schema,sourceZipSha256=SOURCE,geometrySha256=scope.geometry,
        stageSha256=scope.pin,changedRegions=receipt['changedRegions'],runtime='Minecraft 1.21.1 / Fabric Loader 0.20.1 / Fabric API 0.116.19+1.21.1 / Cobblemon 1.8.4',
        preflightUnchanged=True,loopbackOnly=True,whitelistEnforced=True,onlineMode=True,optionalPacksLoaded=False,
        noRconOrQuery=True,eulaRemoved=True,joinedPlayers=0,wildActions=False,rounds=rounds,
        authenticatedLoginVerified=False,gameplayVerified=False,publicDeployment=False)
    with report.open('xb') as f:f.write(dump(final))
    return final

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('stage','cache','java','report','log-dir'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--accept-eula-for-this-fixture',action='store_true',required=True)
    a=vars(p.parse_args());a.pop('accept_eula_for_this_fixture')
    print(json.dumps(launch(**a),indent=2,sort_keys=True))
