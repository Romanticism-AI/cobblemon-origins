"""Generate the dormant canonical kingdom arrival for Java 1.21.1; never edit a save."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
import re

from sparse_world import DRY

NS='origins_canonical_arrival'
# The lethal-fall handler can increment deathCount before DeathTime advances.
# Defer sanctuary movement until the ordinary client has returned to life.
RESPAWN_DISPATCH=(f'execute if score @s owca_death matches 1.. if entity @s[nbt={{DeathTime:0s}}] '
                  f'unless entity @s[nbt={{Health:0.0f}}] run function {NS}:player/respawn')
ARCHIVE=(-90,76,-101)
REALMS = {
    'articuno': (1,'Stillwing Sanctuary','stillwing_court.json','stillwing_court',(-1176,116,-502),-90),
    'zapdos': (2,'Stormlee Sanctuary','Stormlee-Court-Sparse-Job.json','stormlee_court',(672,79,290),180),
    'moltres': (3,'Emberwell Sanctuary','emberwell_court.json','emberwell_court',(-896,104,673),0),
}
POS_BLOCK=re.compile(r'^[a-z0-9_]+$')
VERIFIED_FLOOR=DRY-{'snow_block','packed_ice','blue_ice','ice'}
FILE_MAX=4_000_000


def bounded(path):
    if path.stat().st_size>FILE_MAX:
        raise ValueError(f'Oversize local input: {path.name}')
    return path.read_bytes()


def columns(doc, center):
    x,_,z=center
    blocks={}
    for chunk in doc['chunks']:
        cx,cz=chunk['cx'],chunk['cz']
        for lx,lz,a,b,block in chunk['columns']:
            px,pz=cx*16+lx,cz*16+lz
            if abs(px-x)>1 or abs(pz-z)>1:
                continue
            if type(a) is not int or type(b) is not int or not -64<=a<=b<=319 or not POS_BLOCK.fullmatch(block):
                raise ValueError('Unsafe authored block')
            for y in range(a,b+1):
                p=(px,y,pz)
                if p in blocks:
                    raise ValueError('Overlapping authored cells')
                blocks[p]=block
    return blocks


def proof(doc, center):
    x,y,z=center
    region=columns(doc,center)
    floor=[]
    for dx in range(-1,2):
        for dz in range(-1,2):
            px,pz=x+dx,z+dz
            b=region.get((px,y-1,pz))
            if b not in VERIFIED_FLOOR or any((px,py,pz) in region for py in (y,y+1,y+2)):
                raise ValueError(f'Unsafe pad at {px} {y} {pz}')
            floor.append((px,y-1,pz,b))
    return floor


def inputs(landmarks, neutral):
    m=json.loads(bounded(landmarks/'Canonical-Landmarks-Manifest.json'))
    if m.get('status')!='geometry_only_no_install' or m.get('registered_realm_spawns')!=[]:
        raise ValueError('Expected fresh disconnected runtime with source-bound architecture')
    jobs={e['id']:e for e in m['new_normal_jobs']}
    result={}
    for realm,(code,label,filename,tag,center,yaw) in REALMS.items():
        if tag not in jobs or jobs[tag]['realm']!=realm:
            raise ValueError('Missing authored court verification')
        packed=landmarks/tag/'ORIGINS-Sparse-Terrain-Job.zip'
        if sha256(bounded(packed)).hexdigest()!=jobs[tag]['sha256']:
            raise ValueError(f'Unexpected rebuilt installer for {realm}')
        raw=bounded(landmarks/filename)
        doc=json.loads(raw)
        if doc.get('job_id')!=tag or not doc.get('private_test') or {c.get('realm') for c in doc['chunks']}!={realm}:
            raise ValueError(f'Incorrect court identity: {realm}')
        result[realm]=dict(code=code,label=label,anchor=center,yaw=yaw,pad=proof(doc,center),
                           source_sha256=sha256(raw).hexdigest())
    raw=bounded(neutral/'Threshold-Archive-Neutral-Job.json')
    doc=json.loads(raw)
    if doc.get('schema')!='origins.world-zero.neutral-job.v1' or doc.get('jurisdiction')!='central':
        raise ValueError('Wrong canonical neutral archive input')
    return result, dict(label='Threshold Archive',anchor=ARCHIVE,pad=proof(doc,ARCHIVE),
                        source_sha256=sha256(raw).hexdigest())


def ticket_origins(realm_info, archive):
    """The smallest whole-chunk set containing the audited three-by-three pads."""
    return sorted({(x//16*16,z//16*16) for info in (archive,*realm_info.values())
                   for x,_,z,_ in info['pad']})


def pack(realm_info, archive):
    files={}
    def js(path,obj):files[path]=json.dumps(obj,ensure_ascii=False,sort_keys=True)+'\n'
    def fn(path,*commands):files[f'data/{NS}/function/{path}.mcfunction']='\n'.join(commands)+'\n'
    def obj(path):return f'{NS}:{path}'
    def xyz(p):return ' '.join(map(str,p))
    def chat(msg):return 'tellraw @s '+json.dumps(msg,ensure_ascii=False,separators=(',',':'))
    def guard(p):
        checks=['execute unless dimension minecraft:overworld run return 0']
        for x,y,z,block in p['pad']:
            checks += [f'execute unless loaded {x} {y} {z} run return 0',
                f'execute unless block {x} {y} {z} minecraft:{block} run return 0']
            for dy in (1,2,3):
                checks += [f'execute unless block {x} {y+dy} {z} minecraft:air run return 0']
        return checks

    # Game-server operator gating, not exported in the creative review save.
    # Duplicate objective-add on reload is intentionally harmless; preserve
    # per-player realm, clear only arming and pending input.
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS canonical arrival private candidate (off by default)'}})
    js('data/minecraft/tags/function/load.json',{'values':[obj('load')]})
    js('data/minecraft/tags/function/tick.json',{'values':[obj('tick')]})
    fn('load','scoreboard objectives add owca_gate dummy','scoreboard objectives add owca_input trigger',
       'scoreboard objectives add owz_realm dummy','scoreboard objectives add owca_death deathCount',
       'scoreboard objectives add owca_move dummy','scoreboard objectives add owz_entry_safe dummy','scoreboard players set #armed owca_gate 0',
       'scoreboard players reset * owca_input',
       'scoreboard objectives add owca_ticket dummy',
       f'function {obj("ticket/release")}')
    prepare=[]
    release=[]
    status=[]
    for i,(cx,cz) in enumerate(ticket_origins(realm_info,archive)):
        slot=f'#pad{i}'
        coords=f'{cx} {cz}'
        prepare.append(f'function {obj("ticket/take/"+str(i))}')
        # A vanilla forced ticket already present belongs to its operator.
        # Store ownership only after our own successful addition.
        fn('ticket/take/'+str(i),
           f'execute if score {slot} owca_ticket matches 1 run return 0',
           f'execute in minecraft:overworld store success score #seen owca_ticket run forceload query {coords}',
           'execute if score #seen owca_ticket matches 1 run return 0',
           f'execute in minecraft:overworld store success score {slot} owca_ticket run forceload add {coords}')
        release += [
            f'execute if score {slot} owca_ticket matches 1 in minecraft:overworld run forceload remove {coords}',
            f'scoreboard players reset {slot} owca_ticket']
        status.append(f'execute in minecraft:overworld run forceload query {coords}')
    fn('ticket/release',*release,'return 1')
    fn('operator/preload','execute unless dimension minecraft:overworld run return 0',
       'execute if entity @a run return 0',*prepare,
       'say Arrival preflight requested. Check the four pads before arming.','return 1')
    fn('operator/ticket_status',*status,'return 1')
    x,y,z=archive['anchor']
    near=f'x={x+0.5},y={y},z={z+0.5},distance=..6'
    fn('archive/valid',*guard(archive),'return 1')
    fn('operator/arm',f'execute unless function {obj("archive/valid")} run return 0',
       *(f'execute unless function {obj("pad/"+r)} run return 0' for r in REALMS),
       'scoreboard players set #armed owca_gate 1','return 1')
    fn('operator/disarm','scoreboard players set #armed owca_gate 0',
       'scoreboard players reset * owca_input',f'function {obj("ticket/release")}', 'return 1')
    fn('operator/set_entry_spawn','execute unless score #armed owca_gate matches 1 run return 0',
      f'execute unless function {obj("archive/valid")} run return 0',
      f'setworldspawn {xyz(archive["anchor"])} 0','gamerule spawnRadius 0','return 1')
    fn('tick','execute unless score #armed owca_gate matches 1 run return 0',
       f'execute as @a[gamemode=adventure] at @s run function {obj("player/tick")}')
    fn('player/tick','scoreboard players add @s owz_realm 0',
       'scoreboard players add @s owz_entry_safe 0',
       f'execute if score @s owz_entry_safe matches 1.. run function {obj("player/protection")}',
       f'execute if score @s owz_realm matches 0 if dimension minecraft:overworld if entity @s[{near}] run scoreboard players enable @s owca_input',
       f'execute if score @s owz_realm matches 0 if dimension minecraft:overworld if entity @s[tag=!owca_intro,{near}] if function {obj("archive/valid")} run function {obj("archive/introduce")}',
       f'execute if score @s owca_input matches 1.. run function {obj("player/input")}',
       RESPAWN_DISPATCH)
    fn('player/input',
       'execute unless score #armed owca_gate matches 1 run return 0',
       'execute unless score @s owz_realm matches 0 run return run scoreboard players set @s owca_input 0',
       'execute unless dimension minecraft:overworld run return run scoreboard players set @s owca_input 0',
       f'execute unless entity @s[{near}] run return run scoreboard players set @s owca_input 0',
       f'execute unless function {obj("archive/valid")} run return run scoreboard players set @s owca_input 0',
       f'execute if score @s owca_input matches 1 run return run function {obj("archive/menu")}',
       *(f'execute if score @s owca_input matches {10*v["code"]} run return run function {obj("choose/"+r)}' for r,v in realm_info.items()),
       'scoreboard players set @s owca_input 0','return 0')
    fn('archive/introduce',chat([{'text':'Archive Sage: ','color':'gold'},
             {'text':'Choose a home before heading out. ','color':'white'},
             {'text':'[View sanctuaries]','color':'aqua','clickEvent':
                 {'action':'run_command','value':'/trigger owca_input set 1'}}]),
       'tag @s add owca_intro')
    fn('archive/menu','scoreboard players set @s owca_input 0',chat({'text':'Choose your home sanctuary. This binds your return point.','color':'gold'}),
       *(chat({'text':v['label'],'color':'aqua','clickEvent':{'action':'run_command',
                   'value':f'/trigger owca_input set {10*v["code"]}'}}) for v in realm_info.values()))
    fn('player/respawn',
       *(f'execute if score @s owz_realm matches {v["code"]} run return run function {obj("respawn/"+r)}' for r,v in realm_info.items()),
       'scoreboard players set @s owca_death 0','return 0')
    fn('player/protection',
       'execute unless dimension minecraft:overworld run return run scoreboard players set @s owz_entry_safe 0',
       *(f'execute if score @s owz_realm matches {v["code"]} run return run function {obj("protection/"+r)}' for r,v in realm_info.items()),
       'scoreboard players set @s owz_entry_safe 0')
    for r,v in realm_info.items():
        code=v['code']
        ax,ay,az=v['anchor']
        home=xyz(v['anchor'])
        fn('pad/'+r,*guard(v),'return 1')
        vicinity=f'x={ax+0.5},y={ay},z={az+0.5},distance=..7'
        fn('protection/'+r,
           f'execute unless entity @s[{vicinity}] run return run scoreboard players set @s owz_entry_safe 0',
           'scoreboard players remove @s owz_entry_safe 1',
           'effect give @s minecraft:resistance 1 3 true')
        fn('choose/'+r,'scoreboard players set @s owca_input 0',
           'execute unless score #armed owca_gate matches 1 run return 0',
           'execute unless score @s owz_realm matches 0 run return 0',
           'execute unless dimension minecraft:overworld run return 0',
           f'execute unless entity @s[{near}] run return 0',
           f'execute unless function {obj("archive/valid")} run return 0',
           f'execute unless function {obj("pad/"+r)} run return run '+chat({'text':'That sanctuary is not safe to enter yet.','color':'yellow'}),
           f'execute unless function {obj("move/"+r)} run return 0',
           f'scoreboard players set @s owz_realm {code}',
           'scoreboard players set @s owca_death 0',
           chat({'text':f'Home bound: {v["label"]}','color':'green'}),'return 1')
        fn('move/'+r,'scoreboard players set @s owca_move 0',
           f'execute in minecraft:overworld unless function {obj("pad/"+r)} run return 0',
           f'execute in minecraft:overworld store success score @s owca_move run teleport @s {ax+0.5} {ay} {az+0.5} {v["yaw"]} 0',
           'execute unless score @s owca_move matches 1 run return 0',
           f'execute in minecraft:overworld run spawnpoint @s {home} {v["yaw"]}',
           'scoreboard players set @s owz_entry_safe 80',
           'return 1')
        fn('respawn/'+r,'execute unless score #armed owca_gate matches 1 run return 0',
           f'execute unless score @s owz_realm matches {code} run return 0',
           f'execute unless function {obj("move/"+r)} run return 0',
           'scoreboard players set @s owca_death 0','return 1')
    return files


def write(out,files):
    sys_path=Path(__file__).resolve().parent/'platform'
    import sys
    sys.path.insert(0,str(sys_path))
    from offline_anvil import zip_item
    with ZipFile(out,'x') as z:
        for k,value in sorted(files.items()):
            zip_item(z,k,value.encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('landmarks','neutral','output','proof'):
        p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    realms,archive=inputs(a.landmarks,a.neutral)
    write(a.output,pack(realms,archive))
    a.proof.write_text(json.dumps({'runtime_armed':False,'canon':True,'realms':realms,'archive':archive,
                                  'client_verified':False,'server_started':False},indent=2)+'\n')
