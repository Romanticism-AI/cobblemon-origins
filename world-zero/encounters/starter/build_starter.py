"""Private ordinary starter controller. Generates vanilla commands, never installs a pack."""
import argparse
from collections import deque
from hashlib import sha256
import json
from pathlib import Path

NS='origins_starter'
REGIONS={'moraine':1,'reedglass':2,'cinderline':3}
STAGES=('start','prepare','test','combine')
REVIEWED={
'moraine':{'proof':'e2dfcef302f8905893267a8510d271d3bdb42290b6118505d71c6c5b96d3307e',
 'jobs':['53501d1d17685fe95304251664d3e93df15e18ea201b2b36eac132cc7e1e032a',
         '19f8e3332e4a519b284d504352d8c038ab498f41e03480fb1307cc37f7bf7fe7'],
 'anchorPaths':{'start':'threshold','prepare':'control_stances.Screen Lever','test':'control_stances.Settling Gauge',
                'combine':'control_stances.Runner Ledge','guardian':'chambers.Runner Vault.feet','return':'return_socket'}},
'reedglass':{'proof':'dcc8ac996851e8cb2fd19d2caba432d685b1b028a2add74e86f1b3a10fbf12a7',
 'jobs':['dc38b662eb5f2635c08c66b065d9f70f6a74bff8ac33577af15345f965ea5b43']},
'cinderline':{'proof':'da8f40c41946cf4eef8b6d54f1bd61d7b8211fa243e23da11c11dd78c2f72dd8',
 'jobs':['f0a0b2c3cc2be4a11cd97ab883c22dc6ae88081d6ec377ca10dbbbae817db93c']}}

HINT={
'moraine':('Lee el agua desde el abrigo.','Compara la marca de agua desde el descanso seco.',
            'Únete en el borde protegido; el guardián real requiere un vínculo de combate aparte.'),
'reedglass':('Lee el caudal desde la pasarela seca.','Comprueba ambos ramales desde el alivio.',
              'Reúnete en la ribera seca antes de cualquier combate.'),
'cinderline':('Revisa la cantera desde el primer abrigo.','Comprueba fractura y ventilación.',
              'Reúnete junto al frente estable; no se concede victoria por inspeccionar.')}
UNSAFE={'water','lava','magma_block','powder_snow','fire','soul_fire','air','cave_air','void_air'}
AIR={'air','cave_air','void_air'}

def digest(p):return sha256(p.read_bytes()).hexdigest()

def dry_positions(job,anchors):
    blocks={}
    for chunk in job['chunks']:
        for x,z,y0,y1,m in chunk['columns']:
            for y in range(y0,y1+1):blocks[chunk['cx']*16+x,y,chunk['cz']*16+z]=m
    def dry(x,y,z):
        return (blocks.get((x,y-1,z),'air') not in UNSAFE
                and blocks.get((x,y,z),'air') in AIR
                and blocks.get((x,y+1,z),'air') in AIR)
    def walk(start,targets):
        if not dry(*start):raise ValueError(('not supported',start))
        seen={start};q=deque([start])
        while q and not targets.issubset(seen):
            x,y,z=q.popleft()
            for i,j in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                for h in (y,y-1,y+1):
                    loc=(i,h,j)
                    if loc in seen or not dry(*loc):continue
                    if h>y and blocks.get((x,h+1,z),'air') not in AIR:continue
                    if h<y and blocks.get((i,y+1,j),'air') not in AIR:continue
                    seen.add(loc);q.append(loc)
        if not targets.issubset(seen):raise ValueError(('no dry link',targets-seen))
    for p in anchors.values():walk(p,set(anchors.values()))
    return {k:blocks[(x,y-1,z)] for k,(x,y,z) in anchors.items()}

def load_manifest(path):
    manifest=json.loads(path.read_text())
    if manifest.get('schema')!='origins/canonical-starter-room-contract/1' or not set(manifest['rooms']) or set(manifest['rooms'])-set(REGIONS):
        raise ValueError('requires named canonical starter room jobs')
    for name,room in manifest['rooms'].items():
        if room['publicActivation'] is not False or room['reviewedGeometry'] is not True:
            raise ValueError('not an inactive reviewed room')
        if set(room['anchors'])!=set((*STAGES,'return','guardian')):raise ValueError('incomplete placements')
        a={k:tuple(v) for k,v in room['anchors'].items()}
        if (len(set(a.values()))!=len(a) or any(len(p)!=3 or any(type(x)!=int for x in p) for p in a.values())):
            raise ValueError('ambiguous anchor')
        job_names=room['job'] if isinstance(room['job'],list) else [room['job']]
        hashes=room['jobSha256'] if isinstance(room['jobSha256'],list) else [room['jobSha256']]
        proof=path.parent/room['proof']
        published=REVIEWED[name]
        if hashes!=published['jobs'] or room['proofSha256']!=published['proof']:
            raise ValueError('not one of the source-reviewed canonical room contracts')
        jobs=[path.parent/file for file in job_names]
        if [digest(j) for j in jobs]!=hashes or digest(proof)!=published['proof']:
            raise ValueError('content changed from placement review')
        data=[json.loads(job.read_text()) for job in jobs];p=json.loads(proof.read_text())
        if (any(part.get('schema')!='origins.world-zero.sparse-job.v1' for part in data) or
                any(p.get(k,False) is not False for k in ('new_runtime','installed','runtime_installed','client_verified'))):
            raise ValueError('unexpected geometry proof')
        names=published.get('anchorPaths',{k:'anchors.'+('entry' if k=='start' else k) for k in a})
        def read_location(path):
            node=p
            for field in path.split('.'):node=node[field]
            return tuple(node)
        if set(names)!=set(a) or any(read_location(v)!=a[k] for k,v in names.items()):
            raise ValueError('anchor mismatch against room proof')
        room['supports']=dry_positions({'chunks':[chunk for part in data for chunk in part['chunks']]},a)
        room['anchors']=a
    return manifest['rooms']

def fixture_rooms():
    # Syntax fixture only. Never eligible for hooks or admission.
    return {n:{'anchors':{k:(1000*code+5*i,80,1000*code) for i,k in enumerate((*STAGES,'return','guardian'))}}
            for n,code in REGIONS.items()}

def build(out,rooms,*,verified=False,hooks=False):
    if hooks and not verified:raise ValueError('fixtures cannot enable private hooks')
    def put(p,s):
        fn=out/p;fn.parent.mkdir(parents=True,exist_ok=True);fn.write_text(s+'\n')
    def js(p,o):put(p,json.dumps(o,ensure_ascii=False,indent=2))
    def fn(p,s):put(f'data/{NS}/function/'+p+'.mcfunction',s)
    def tell(s,color='aqua'):
        return 'title @s actionbar '+json.dumps({'text':s,'color':color},ensure_ascii=False)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS canonical ordinary starter authority, dormant'}})
    js('room-contract.json',{'verifiedGeometry':verified,'privateHooks':hooks,
                                'liveAuthority':False,'nativeVictory':False,'rooms':rooms})
    for n in ('load','tick'):js(f'data/minecraft/tags/function/{n}.json',{'values':[f'{NS}:{n}'] if hooks else []})
    objs=('ctl','clock','nonce','group','size','site','role','level','exp','stage','seen',
          'bg','bz','bs','br','dm','live')
    fn('load','\n'.join([*(f'scoreboard objectives add ocs_{s} dummy' for s in objs),
            'scoreboard objectives add ocs_request trigger','scoreboard objectives add ocs_deaths deathCount',
            'scoreboard players set #armed ocs_ctl 0','scoreboard players set #geometry ocs_ctl 0',*(f'scoreboard players set #room_{k} ocs_ctl 0' for k in rooms)]))
    fn('tick',f'''execute store result score #now ocs_clock run time query gametime
execute as @a[scores={{ocs_nonce=1..,ocs_stage=0..4}}] run function {NS}:reconcile
execute as @a[scores={{ocs_request=1..4}}] at @s run function {NS}:request
scoreboard players reset @a ocs_request
scoreboard players enable @a[scores={{ocs_nonce=1..,ocs_stage=0..4}}] ocs_request''')
    snapshot='data remove storage origins_starter:tmp nonce\nexecute store result storage origins_starter:tmp nonce int 1 run scoreboard players get @s ocs_nonce'
    fn('authority/read',snapshot+f'\nscoreboard players set #alive ocs_ctl 0\nfunction {NS}:macro/read with storage origins_starter:tmp')
    fn('macro/read','$execute if score #r$(nonce) ocs_live matches 1 run scoreboard players set #alive ocs_ctl 1')
    fn('macro/admit','$execute unless score #r$(nonce) ocs_live matches 0..1 run scoreboard players set #r$(nonce) ocs_live 1')
    fn('macro/cancel','$scoreboard players set #r$(nonce) ocs_live 0')
    fn('request',f'''execute if score @s ocs_request matches 3 if score @s ocs_stage matches 0..4 if score @s ocs_nonce = @s ocs_seen run function {NS}:close
execute if score @s ocs_request matches 4 if score @s ocs_stage matches 0..4 run function {NS}:status
execute if score @s ocs_request matches 1..2 if score @s ocs_nonce matches 1.. run function {NS}:check''')
    fn('status','\n'.join([f'execute if score @s ocs_stage matches {i} run '+tell(s) for i,s in enumerate((
        '0: comienza en el refugio con /trigger ocs_request set 1.',
        '1: preparación. Usa /trigger ocs_request set 2 en el control.',
        '2: prueba. Confirma el siguiente control.',
        '3: combinación. Reúnete si vas en dupla.',
        '4: trayecto confirmado; no es victoria. Puedes salir con 3.'))]))
    # Untrusted players can only send a request, never issue a ticket. Nonce
    # lifetime is persisted as its own scoreboard holder for offline revocation.
    fn('close',snapshot+f'\nfunction {NS}:macro/cancel with storage origins_starter:tmp\nfunction {NS}:drop')
    fn('drop','\n'.join([*(f'scoreboard players reset @s ocs_{k}' for k in ('nonce','group','size','site','role','level','exp','stage','bg','bz','bs','br','dm')),
                         tell('Intento cerrado. El camino de regreso sigue libre.','yellow')]))
    fn('reconcile',f'''execute unless score @s ocs_nonce = @s ocs_seen run return run function {NS}:drop
function {NS}:authority/read
execute if score #alive ocs_ctl matches 0 run return run function {NS}:drop
execute unless score #now ocs_clock matches 0.. run return run function {NS}:close
execute unless score @s ocs_exp > #now ocs_clock run return run function {NS}:close
execute unless score @s owz_realm = @s ocs_bs run return run function {NS}:close
execute unless score @s ocs_deaths = @s ocs_dm run return run function {NS}:close''')
    guards='if score @s ocs_nonce = @s ocs_seen if score @s ocs_group = @s ocs_bg if score @s ocs_size = @s ocs_bz if score @s ocs_role = @s ocs_br if score @s ocs_site = @s ocs_bs if score @s ocs_exp > #now ocs_clock if score @s ocs_deaths = @s ocs_dm'
    common='if score #build owz_state matches 2 if score #armed ocs_ctl matches 1 if score #now ocs_clock matches 0..'
    verified_guard='if score #geometry ocs_ctl matches 1'
    fns=[]; admissions=[]
    for site in rooms:
        code=REGIONS[site]
        anchors=rooms[site]['anchors']
        def pos(pos):x,y,z=pos;return f'{x+.5} {y} {z+.5}'
        siteguard=f'{common} {verified_guard} if score #room_{site} ocs_ctl matches 1'
        def footprint(label):
            x,y,z=anchors[label];material=rooms[site].get('supports',{}).get(label,'stone')
            mat=material if ':' in material else 'minecraft:'+material
            return f'if block {x} {y-1} {z} {mat} if block {x} {y} {z} minecraft:air if block {x} {y+1} {z} minecraft:air'
        realm=f'owz_realm={code},ocs_site={code}'
        admissions.append(f'execute at @s if dimension minecraft:overworld positioned {pos(anchors["start"])} {siteguard} {footprint("start")} if entity @s[distance=..5,gamemode=!spectator,scores={{{realm},ocs_level=3..,ocs_nonce=1..,ocs_group=1..,ocs_size=1..2,ocs_role=1..2}}] if score @s ocs_role <= @s ocs_size if score @s ocs_exp > #now ocs_clock run function {NS}:authority/admit_verified')
        for n,label in enumerate(STAGES):
            point=pos(anchors[label]);requested=1 if n==0 else 2
            a=2 if n==2 else 1;b=3-a
            guard=f'execute at @s if dimension minecraft:overworld positioned {point} {siteguard} {footprint(label)} if entity @s[distance=..2.7,gamemode=!spectator,scores={{{realm},ocs_stage={n},ocs_request={requested},ocs_level=3..}}] {guards}'
            fns.append(f'{guard} if score @s ocs_size matches 1 if score @s ocs_role matches 1 run return run function {NS}:step/{site}/{label}')
            fns.append(f'{guard} if score @s ocs_size matches 2 if score @s ocs_role matches {a} run return run function {NS}:pair/{site}/{label}')
            msg=(HINT[site][n] if n<3 else 'Ruta de control confirmada, sin guardianes ni pago.')
            fn(f'step/{site}/{label}',f'scoreboard players add @s ocs_stage 1\n'+tell(msg))
            peers=f'@a[distance=..3.3,gamemode=!spectator,scores={{{realm},ocs_stage={n},ocs_role={b},ocs_size=2,ocs_level=3..}}]'
            fn(f'pair/{site}/{label}',f'''tag @a[tag=ocs_actor] remove ocs_actor
tag @a[tag=ocs_peer] remove ocs_peer
tag @s add ocs_actor
scoreboard players set #matches ocs_ctl 0
execute as {peers} at @s if dimension minecraft:overworld {guards} if score @s ocs_group = @a[tag=ocs_actor,limit=1] ocs_group if score @s ocs_nonce = @a[tag=ocs_actor,limit=1] ocs_nonce run function {NS}:mark
execute if score #matches ocs_ctl matches 1 run function {NS}:accept/{site}/{label}
execute unless score #matches ocs_ctl matches 1 run {tell('Tu compañero inscrito debe estar presente en este control.','yellow')}
tag @a[tag=ocs_actor] remove ocs_actor
tag @a[tag=ocs_peer] remove ocs_peer''')
            fn(f'accept/{site}/{label}',f'''scoreboard players add @a[tag=ocs_peer,limit=1] ocs_stage 1
function {NS}:step/{site}/{label}''')
    fn('authority/admit','\n'.join(admissions))
    fn('authority/admit_verified',f'''execute unless score @s ocs_seen matches 0.. run scoreboard players set @s ocs_seen 0
execute if score @s ocs_nonce > @s ocs_seen run function {NS}:authority/bind''')
    fn('authority/bind',snapshot+f'''\nfunction {NS}:macro/admit with storage origins_starter:tmp
function {NS}:authority/read
execute unless score #alive ocs_ctl matches 1 run return 0
scoreboard players operation @s ocs_seen = @s ocs_nonce
scoreboard players operation @s ocs_bg = @s ocs_group
scoreboard players operation @s ocs_bz = @s ocs_size
scoreboard players operation @s ocs_bs = @s ocs_site
scoreboard players operation @s ocs_br = @s ocs_role
scoreboard players add @s ocs_deaths 0
scoreboard players operation @s ocs_dm = @s ocs_deaths
scoreboard players set @s ocs_stage 0''')
    fn('check',f'function {NS}:authority/read\nexecute unless score #alive ocs_ctl matches 1 run return 0\n'+'\n'.join(fns))
    fn('mark','tag @s add ocs_peer\nscoreboard players add #matches ocs_ctl 1')
    # A reviewed package sets no flags on its own. Authority must provision
    # both group identity and explicit realm geometry verification each boot.
    if verified:
        fn('geometry/verified','scoreboard players set #geometry ocs_ctl 1')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path);p.add_argument('--manifest',type=Path)
    p.add_argument('--private-hooks',action='store_true')
    a=p.parse_args()
    if a.private_hooks and not a.manifest:p.error('provide verified canonical room artifacts')
    build(a.output,load_manifest(a.manifest) if a.manifest else fixture_rooms(),
          verified=bool(a.manifest),hooks=a.private_hooks)

