"""Private, canonical Frostpine class drills. Reuses the six fixture effects; no native targets."""
import argparse,hashlib,json,math,sys
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife'))
from continental_hunt import read_habitat_proof
JOB='823274f6aa44502162a47d7daa4042bad57d4af3309884aa998cbb36fd9c1155'
NS='origins_canonical_drills'
LANE=(-1298,105,-457,-1291,107,-444)
TARGET=(-1295,105,-447)
FAR=(-1294,105,-455)
# Same names, IDs, cooldown and effects as scope-verified private_lab fixtures.
DRILLS=(
 (1,'Front Guard Drill',180,3,5,0,'resistance 2 0'),
 (2,'Incision Drill',180,2,5,0,None),
 (3,'Aim Drill',180,4,23,13,None),
 (4,'Burst Drill',180,3,17,0,None),
 (5,'Sanctuary Drill',180,0,0,0,'regeneration 3 0'),
 (6,'Ward Drill',200,0,0,0,'absorption 4 0'),
)
AIR={'air','cave_air','void_air'}
FLOOR={'tuff','andesite','stone','snow_block','dirt','grass_block'}

def read(p,sha):
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=sha:raise ValueError('unexpected canonical geometry')
 return json.loads(b)

def verify(proof,job):
 a,_=read_habitat_proof(proof,'bed_candidates','articuno','')
 b=read(job,JOB)
 if a.get('installed') is not False or a['realm']!='articuno' or b['job_id']!='frostpine_hollow' or b['private_test'] is not True:
  raise ValueError('not the reviewed dry Frostpine trial geometry')
 if {FAR,TARGET}-{tuple(p) for p in a['bed_candidates']}:raise ValueError('unreviewed practice endpoints')
 d={}
 for c in b['chunks']:
  if c['realm']!='articuno':raise ValueError('wrong realm')
  for x,z,y,yy,material in c['columns']:
   for k in range(y,yy+1):
    key=(c['cx']*16+x,k,c['cz']*16+z)
    if key in d:raise ValueError('duplicate sparse voxel')
    d[key]=material
 # Verified 3-block-high clear termini and a documented far aim line.
 for x,y,z in (FAR,TARGET):
  if d.get((x,y-1,z)) not in FLOOR or any(d.get((x,y+k,z),'air') not in AIR for k in range(3)):
   raise ValueError('no standable fixture origin')
 samples=trace(d)
 if not (13<len(samples)<=24):raise ValueError('Aim Drill example not clear/in range')
 return d

def trace(d,start=FAR,finish=TARGET,max_steps=24,radius=.62):
 a=(start[0]+.5,start[1]+1.62,start[2]+.5)
 b=(finish[0]+.5,finish[1]+.15,finish[2]+.5)
 feet=(finish[0]+.5,finish[1],finish[2]+.5)
 length=math.dist(a,b)
 samples=[]
 for n in range(1,max_steps+1):
  pos=tuple(u+(v-u)*n*.5/length for u,v in zip(a,b))
  point=tuple(map(math.floor,pos))
  if d.get(point,'air') not in AIR:return []
  samples.append(point)
  if math.dist(pos,feet)<=radius:return samples
 return []

def witnesses(blocks):
 positions={}
 for x,y,z in (FAR,TARGET):
  for i in range(x-1,x+2):
   for k in range(z-1,z+2):
    floor=blocks.get((i,y-1,k))
    if floor not in FLOOR:raise ValueError('3x3 practice pad floor must be authored')
    positions[i,y-1,k]=floor
    for j in range(y,y+3):
     if blocks.get((i,j,k),'air') not in AIR:raise ValueError('practice pad ceiling obstruction')
     positions[i,j,k]='air'
 for point in trace(blocks):
  if positions.get(point,'air')!='air':raise ValueError('conflicting line witness')
  positions[point]='air'
 return positions

def build(blocks, proof_sha=None):
 files={}
 def js(p,o):files[p]=json.dumps(o,separators=(',',':'))+'\n'
 def fn(p,*lines):files[f'data/{NS}/function/{p}.mcfunction']='\n'.join(lines)+'\n'
 def call(f):return f'function {NS}:{f}'
 def req(test):return 'execute unless '+test+' run return 0'
 def chat(t):return 'tellraw @s '+json.dumps({'text':t,'color':'aqua'})
 def set(n,v):return f'scoreboard players set @s owad_{n} {v}'
 box=f'x={LANE[0]},y={LANE[1]},z={LANE[2]},dx={LANE[3]-LANE[0]},dy={LANE[4]-LANE[1]},dz={LANE[5]-LANE[2]}'
 player=f'@s[{box},gamemode=adventure,scores={{owz_realm=1}}]'
 target='@e[type=minecraft:husk,tag=owad.frostpine_dummy,nbt={NoAI:1b,DeathLootTable:"minecraft:empty"},distance=..0.62,sort=nearest,limit=1]'
 x,y,z=TARGET
 fixed=f'@s[x={x+.5},y={y},z={z+.5},distance=..0.85]'
 js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS Frostpine private canonical drills (OFF)'}})
 for name in ('load','tick'):js(f'data/minecraft/tags/function/{name}.json',{'replace':False,'values':[NS+':'+name]})
 fn('load',*(f'scoreboard objectives add owad_{key} {kind}' for key,kind in (
       ('gate','dummy'),('use','trigger'),('cool','dummy'),('cast','dummy'),('hit','dummy'),
       ('power','dummy'),('steps','dummy'),('minimum','dummy'),('valid','dummy'),('outcome','dummy')) ),
    'scoreboard players set #armed owad_gate 0','scoreboard players set #baked owad_gate 0','scoreboard players reset * owad_use','scoreboard players reset * owad_cast')
 options=['execute if score #private owzw_on matches 1.. run return 0',
          req('score #armed owpa_gate matches 1'),req('score #armed owca_gate matches 1')]
 installer=req('score #frostpine_hollow owzs_stage matches 2')
 geometry=witnesses(blocks)
 fn('geometry/witness',req('dimension minecraft:overworld'),
    *(q for (x,y,z),b in sorted(geometry.items()) for q in
       (req(f'loaded {x} {y} {z}'),req(f'block {x} {y} {z} minecraft:{b}'))),
    'return 1')
 fn('operator/arm',*options,installer,'scoreboard players set #baked owad_gate 0',
    'scoreboard players set #armed owad_gate 1','return 1')
 fn('operator/arm_baked',*options,
    'execute in minecraft:overworld unless '+call('geometry/witness')+' run return 0',
    'scoreboard players set #baked owad_gate 1','scoreboard players set #armed owad_gate 1','return 1')
 fn('operator/disarm','scoreboard players set #armed owad_gate 0','scoreboard players set #baked owad_gate 0',
    'scoreboard players reset * owad_use','scoreboard players reset * owad_cast','return 1')
 fn('world',req('score #armed owad_gate matches 1'),*options,
    'execute if score #baked owad_gate matches 1 run return 1',installer,'return 1')
 fn('tick','execute unless '+call('world')+' run return run '+call('clear'),
    'execute as @a[scores={owad_use=1..}] at @s unless '+call('session')+' run scoreboard players set @s owad_use 0',
    'scoreboard players remove @a[scores={owad_cool=1..}] owad_cool 1',
    'execute as @a[scores={owz_realm=1}] at @s run '+call('player'))
 fn('clear','execute if entity @a[scores={owad_use=1..}] run scoreboard players reset * owad_use','return 0')
 fn('player','execute if score @s owad_use matches 1 run '+call('cast'),
    'execute if score @s owad_use matches 2 run '+call('status'),set('use',0),
    'execute if '+call('session')+' run scoreboard players enable @s owad_use')
 fn('session',req(call('world')),req('dimension minecraft:overworld'),req('entity '+player),
    req('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
 fn('cast',req(call('session')),
    'execute if score #baked owad_gate matches 1 unless '+call('geometry/witness')+' run return run '+chat('The baked Frostpine lane no longer matches its geometry.'),
    'scoreboard players add @s owad_cool 0',
    'execute unless score @s owad_cool matches 0 run return run '+chat('Your starter drill is still recovering.'),
    req('loaded ~ ~ ~'),req('block ~ ~ ~ minecraft:air'),req('block ~ ~1 ~ minecraft:air'),
    'execute if block ~ ~-1 ~ minecraft:air run return 0',
    set('outcome',0),set('cast',1),*(f'execute if score @s owzp_class matches {i} run '+call(f'role/{i}') for i,*_ in DRILLS),
    set('cast',0),call('feedback'))
 fn('status',req(call('session')),'scoreboard players add @s owad_cool 0',
    *(f'execute if score @s owzp_class matches {i} run '+chat(name+' · Use /trigger owad_use set 1') for i,name,*_ in DRILLS),
    'tellraw @s '+json.dumps(['Remaining cooldown (ticks): ',{'score':{'name':'@s','objective':'owad_cool'}}]))
 fn('feedback',
    'execute if score @s owad_outcome matches 0 run '+chat('No effect registered. Check the target, range, and line of sight.'),
    'execute if score @s owad_outcome matches 1 run '+chat('The practice target registered a hit.'),
    'execute if score @s owad_outcome matches 2 run '+chat('Your self-effect was applied.'),
    'execute if score @s owad_outcome matches 3 run '+chat('Hit registered and your self-effect was applied.'))
 fn('bound_cast',req('score @s owad_cast matches 1'),
    'execute positioned as @s unless '+call('session')+' run return 0','return 1')
 fn('trace',req(call('bound_cast')),req('loaded ~ ~ ~'),
    'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
    'execute if entity '+target+' run return run '+call('impact'),
    'execute if score @s owad_minimum matches 1.. run scoreboard players remove @s owad_minimum 1',
    'scoreboard players remove @s owad_steps 1',
    'execute if score @s owad_steps matches 1.. positioned ^ ^ ^0.5 run '+call('trace'))
 fn('impact',req(call('bound_cast')),set('valid',0),
    f'execute store success score @s owad_valid as {target} if entity {fixed}',
    req('score @s owad_valid matches 1'),
    'execute if score @s owad_minimum matches 1.. run return run '+chat('The practice target is too close for Aim Drill.'),
    *(f'execute if score @s owad_power matches {p} store success score @s owad_hit run damage {target} {p} minecraft:player_attack by @s' for p in (2,3,4)))
 for i,name,cool,power,reach,minimum,buff in DRILLS:
  lines=[req(call('bound_cast')),req(f'score @s owzp_class matches {i}'),
         set('cool',cool),chat(name+' · private practice')]
  if buff:lines += [f'execute store success score @s owad_valid run effect give @s minecraft:{buff} true',
                     'execute if score @s owad_valid matches 1 run '+set('outcome',2)]
  if power:lines += [set('hit',0),set('minimum',minimum),set('steps',reach+1),set('power',power),
                     'execute anchored eyes positioned ^ ^ ^0.5 anchored feet run '+call('trace'),
                     'execute if score @s owad_hit matches 1 run scoreboard players add @s owad_outcome 1']
  if i==2:lines += ['execute if score @s owad_hit matches 1 store success score @s owad_valid run effect give @s minecraft:speed 2 0 true',
                    'execute if score @s owad_hit matches 1 if score @s owad_valid matches 1 run '+set('outcome',3)]
  if i==4:lines.append('execute if score @s owad_hit matches 1 run particle minecraft:enchant ~ ~1 ~ 0.1 0.3 0.1 0.1 8 normal @s')
  fn(f'role/{i}',*lines)
 js('origins-drill-proof.json',{'fixture':True,'nativeCombat':False,'articunoOnly':True,'area':LANE,'target':TARGET,
                              'farPoint':FAR,'bakedWitnesses':len(geometry),'aimSamples':len(trace(blocks)),'proofSha256':proof_sha,'jobSha256':JOB})
 return files

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 for k in ('proof','job','out'):parser.add_argument('--'+k,type=Path,required=True)
 a=parser.parse_args()
 files=build(verify(a.proof,a.job),hashlib.sha256(a.proof.read_bytes()).hexdigest())
 with ZipFile(a.out,'x') as z:
  for path,value in sorted(files.items()):
   z.writestr(ZipInfo(path,date_time=(2026,1,1,0,0,0)),value,compress_type=ZIP_DEFLATED,compresslevel=9)
 print(hashlib.sha256(a.out.read_bytes()).hexdigest())
