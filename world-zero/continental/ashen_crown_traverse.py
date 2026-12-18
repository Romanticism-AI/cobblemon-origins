"""Private OFF cooperative held-bearing traverse on continental Ashen Crown."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from frostpine_deadice_fan import zip_item
from galespine_lee_spall import records,payload,walk,first_hit
from offline_anvil import parse_chunk

HOST='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
REGION='cbcfc07904afb9f2a105dd5f2a1da98b9a9afccbe905c14bdf6bf4a0e8cb134a'
PROOF='14f347f164f0d43a47c2ed7117b3f36e49993674a654767351e42d2c39dbd6ca'
FILE='ORIGINS-Private-Rehearsal/region/r.0.4.mca'
NS='origins_crown_traverse'
C='owct_ctl'; IN='owct_input'; ROLE='owct_role'; STAMP='owct_stamp'; LEAVE='owct_leave'; RUN='owct_run'; GUIDE='owct_guide'
SEATS={1:((129,162,2126),'polished_andesite',(131,161,2128),'calcite'),
       2:((158,164,2140),'tuff_bricks',(160,172,2140),'blackstone'),
       3:((193,161,2142),'smooth_basalt',None,None)}
RETREAT=(105,165,2160)
SECONDS=65
GRACE=30

def exact(raw,digest):
    if sha256(raw).hexdigest()!=digest:raise ValueError('exact continental Ashen Crown input required')
    return raw

def geometry(host,proof):
    exact(host.read_bytes(),HOST);exact(proof.read_bytes(),PROOF)
    with ZipFile(host) as z:raw=exact(z.read(FILE),REGION)
    blocks={}
    for k,p in records(raw).items():
        cx,cz=k%32,128+k//32
        if 6<=cx<=13 and 131<=cz<=138:
            for (x,y,z),m in parse_chunk(payload(p),cx,cz).items():
                blocks[16*cx+x,y,16*cz+z]=m.removeprefix('minecraft:')
    for p,f,t,m in SEATS.values():
        x,y,z=p
        if blocks.get((x,y-1,z))!=f or any((x,y+i,z) in blocks for i in range(3)):
            raise ValueError('Ashen native stance changed')
        if t and (blocks.get(t)!=m or first_hit(blocks,(x+.5,y+1.62,z+.5),tuple(a+.5 for a in t))!=t):
            raise ValueError('Ashen native bearing is not the first visible block')
    rooms=[v[0] for v in SEATS.values()]
    steps=[len(walk(blocks,a,b))-1 for a,b in zip(rooms,rooms[1:])]
    exits=[len(walk(blocks,q,RETREAT))-1 for q in rooms]
    return {'source':HOST,'region':REGION,'proof':PROOF,'seats':SEATS,'privateDefaultOff':True,
      'timingExperimental':True,'eligibleLevel':10,'seconds':SECONDS,'graceTicks':GRACE,
      'canonicalAuthoritySettingsWritten':False,'noSpawnOrLoot':True,'nativeRunVerified':False,
      'sameRealmMoltres':True,'adjacentRouteSteps':steps,'retreatPathSteps':exits}

def compile_pack(host,proof):
    info=geometry(host,proof)
    out={}
    def put(name,doc):out[name]=(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n').encode()
    def fn(name,*commands):out[f'data/{NS}/function/{name}.mcfunction']=('\n'.join(commands)+'\n').encode()
    def call(name):return 'function '+NS+':'+name
    def pos(p):return ' '.join(map(str,p))
    def says(t):return 'tellraw @s '+json.dumps({'text':t,'color':'gold'},separators=(',',':'))
    def need(condition):return 'execute unless '+condition+' run return 0'
    def score(holder,o,v):return f'score {holder} {o} matches {v}'
    def set_(holder,o,v):return f'scoreboard players set {holder} {o} {v}'
    def cp(a,o,b,q):return f'scoreboard players operation {a} {o} = {b} {q}'
    def sel(base,extra='',role=None):
        fields='owz_realm=3,owpa_home=3,owpa_slot1=1,owzp_class=1..5,owzp_lv=10,owca_death=0'
        if role:fields+=f',{ROLE}={role}'
        return f'{base}[gamemode=adventure,nbt={{DeathTime:0s}},scores={{{fields}}}'+(','+extra if extra else '')+']'
    def at(p,r):return f'x={p[0]+.5},y={p[1]},z={p[2]+.5},distance=..{r}'
    def here(i):
        return sel('@s',at(SEATS[i][0],.39)+',nbt={OnGround:1b}')
    inside='x=119,y=155,z=2117,dx=91,dy=27,dz=54'
    present=lambda role=None:sel('@a',inside,role)
    core=['score #armed owca_gate matches 1','score #armed owpa_gate matches 1']
    put('pack.mcmeta',{'pack':{'pack_format':48,'description':'Ashen Crown held-bearing traverse • private OFF'}})
    put('origins-ashen-crown-traverse-evidence.json',info)
    for tag in ('load','tick'):
        put(f'data/minecraft/tags/function/{tag}.json',{'values':[NS+':'+tag]})
    fn('load',*(f'scoreboard objectives add {n} {kind}' for n,kind in
       [(C,'dummy'),(IN,'trigger'),(ROLE,'dummy'),(STAMP,'dummy'),(LEAVE,'minecraft.custom:minecraft.leave_game'),(RUN,'dummy'),(GUIDE,'dummy')]),
       f'scoreboard players add #serial {C} 0',call('operator/disarm'))
    fn('operator/arm',*(need(q) for q in core),call('reset'),set_('#armed',C,1),'return 1')
    fn('operator/disarm',set_('#armed',C,0),call('reset'),f'scoreboard players reset * {GUIDE}','return 1')
    fn('reset',*(f'scoreboard players reset * {field}' for field in (ROLE,STAMP,RUN,IN)),
       *(set_(n,C,0) for n in ('#phase','#remaining','#lost','#a','#b','#held')))
    fn('give_up',f'execute as @a[scores={{{ROLE}=1..}}] run '+says('Bearing released. You can leave by the dry rim or start a fresh reading.'),call('reset'),'return 0')
    fn('tick',need(score('#armed',C,1)),*(f'execute unless {s} run return run '+call('operator/disarm') for s in core),
       'execute in minecraft:overworld run '+call('work'))
    fn('work',
       f'execute if score #phase {C} matches 1.. run '+call('lease'),
       f'execute as {present()} at @s if dimension minecraft:overworld run '+call('player'))
    fn('player',f'scoreboard players enable @s {IN}',*(f'execute unless score @s {GUIDE} matches 1 if entity '+sel('@s',at(SEATS[n][0],3.8))+' run '+call('guide') for n in (1,2)),
       f'execute if score @s {IN} matches 1.. run '+call('input'),f'scoreboard players enable @s {IN}')
    fn('input',cp('#in',C,'@s',IN),set_('@s',IN,0),
       f'execute if score #in {C} matches 9 if score @s {ROLE} matches 1.. run return run '+call('give_up'),
       f'execute if score #in {C} matches 1 run return run '+call('hold'),
       f'execute if score #in {C} matches 2 run return run '+call('receive'),
       f'execute if score #in {C} matches 3 run return run '+call('finish'),
       call('guide'))
    def link(label,value):
        return {'text':label,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {IN} set {value}'}}
    fn('guide',set_('@s',GUIDE,1),'tellraw @s '+json.dumps([
       {'text':'Crown Traverse: one Survey Reader holds the pale floor inlay in view. '},
       link('[Hold bearing]',1),{'text':' A second Moltres reads the dark Feather Vault roof rib while the line is live. '},
       link('[Take reading]',2),{'text':' Then walk to the Observatory. '},
       link('[Acknowledge observation]',3),{'text':' Both dry exits stay open. '},link('[Release]',9)],separators=(',',':')))
    for i,(seat,floor,target,mat) in SEATS.items():
        x,y,z=seat
        base=[need('entity '+here(i)),need(f'block {x} {y-1} {z} minecraft:{floor}'),
              *(need(f'block {x} {y+k} {z} minecraft:air') for k in range(3))]
        if target:
            put(f'data/{NS}/predicate/target_{i}.json',{'condition':'minecraft:location_check','predicate':{'position':{
               axis:{'min':v,'max':v+.999999} for axis,v in zip('xyz',target)}}})
            base.extend([need(f'block {pos(target)} minecraft:{mat}'),set_('#ray',C,0),
                         'execute anchored eyes positioned ^ ^ ^0.20 anchored feet run return run '+call(f'ray/{i}')])
            fn(f'ray/{i}',need('loaded ~ ~ ~'),
               f'execute if predicate {NS}:target_{i} if block ~ ~ ~ minecraft:{mat} run return 1',
               'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
               f'scoreboard players add #ray {C} 1',need(score('#ray',C,'..48')),
               'execute positioned ^ ^ ^0.20 run return run '+call(f'ray/{i}'))
        else:base.append('return 1')
        fn(f'witness/{i}',*base)
    def bind(role):
        return [f'scoreboard players add @s {LEAVE} 0',cp('@s',STAMP,'@s',LEAVE),
                cp('@s',RUN,'#serial',C),set_('@s',ROLE,role)]
    fn('hold',need(score('#phase',C,0)),need(score('#serial',C,'0..1999999999')),
       f'execute unless function {NS}:witness/1 run return run '+says('Stand on the pale guide position and aim downward at the calcite inlay first.'),
       f'scoreboard players add #serial {C} 1',*bind(1),set_('#phase',C,1),
       set_('#remaining',C,SECONDS*20),set_('#lost',C,0),
       says('Bearing open while the calcite stays in your view. Your runner can read the Feather Vault roof rib now.'),'return 1')
    fn('receive',need(score('#phase',C,1)),f'execute if score @s {ROLE} matches 1.. run return 0',
       need(score('#held',C,1)),
       f'execute unless function {NS}:witness/2 run return run '+says('Aim upward at the blackstone overhead rib from the Feather Vault station.'),
       *bind(2),set_('#phase',C,2),says('Bearing carried. Take it to the Observatory while the Survey Reader keeps the line.'),'return 1')
    fn('finish',need(score('#phase',C,2)),need(score('@s',ROLE,2)),need(score('#held',C,1)),
       need(f'score @s {RUN} = #serial {C}'),need(f'score @s {LEAVE} = @s {STAMP}'),
       need(f'function {NS}:witness/3'),
       f'execute as @a[scores={{{ROLE}=1..2}}] run '+says('Traverse noted. Compare complete; the stone dais and dry exit remain unchanged.'),
       call('reset'),'return 1')
    valid=lambda n:f'as {present(n)} at @s if dimension minecraft:overworld if score @s {RUN} = #serial {C} if score @s {STAMP} = @s {LEAVE}'
    fn('lease',
       f'scoreboard players remove #remaining {C} 1',
       f'execute if score #remaining {C} matches ..0 run return run '+call('give_up'),
       *(set_(q,C,0) for q in ('#a','#b','#held')),
       f'execute {valid(1)} run scoreboard players add #a {C} 1',
       f'execute {valid(2)} run scoreboard players add #b {C} 1',
       f'execute unless score #a {C} matches 1 run return run '+call('give_up'),
       f'execute if score #phase {C} matches 2 unless score #b {C} matches 1 run return run '+call('give_up'),
       f'execute {valid(1)} if function {NS}:witness/1 run '+set_('#held',C,1),
       f'execute if score #held {C} matches 1 run '+set_('#lost',C,0),
       f'execute unless score #held {C} matches 1 run scoreboard players add #lost {C} 1',
       f'execute if score #lost {C} matches {GRACE}.. run return run '+call('give_up'))
    return out

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('hosted','proof','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    files=compile_pack(a.hosted,a.proof)
    with ZipFile(a.output,'x') as z:
        for n,d in sorted(files.items()):zip_item(z,n,d)
