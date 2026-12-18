"""A private two-reading wetland training circuit, with no yield or spawned specimen."""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import read_region
from outwash_starter_habitats import voxels_between
from slagveil_private_habitat import pin
from wildlife_bridge import export

NS='origins_fulgar_backwater_read'
DRAFT='a2e14cefd49f84667f3f1164e2ea66d8602b9965a3f67ced6070ed372ce5e37f'
NATIVE='7fcc1f561253305a9a625e765e822c21a2a774af53c73c769341521b241a32db'
REGION='region/r.3.1.mca'
LOW=((1892,71,818),(1898,72,817),'clay')
HIGH=((1957,79,859),(1961,81,855),'polished_andesite')
EXIT=(1944,77,892)
TIME=12000
TRIGGER='owbw_read'
STAGE='owbw_stage'
CTL='owbw_ctl'
READY=f'score #armed {CTL} matches 1'
CANON='score #armed owca_gate matches 1'
BOUND=f'score @s owrh_id = #profile {CTL}'
PLAYER=('entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owrh.issued2,'
        'nbt={DeathTime:0s},scores={owz_realm=2,owz_entry_safe=..0,owrh_id=1..,owrh_rank=1..,'
        'owxw_r2=4,owzp_lv=4..6}]')
MSG=('Clay above the dry cutoff marks the last high pool. Follow the rim to read the broken wash deflector.',
     'The broken deflector kept runoff below the moss bench. Leave the plant intact and retreat by the high bank to the old east road.',
     'Backwater reading closed at the east road. No fish, fiber or progression awarded.')


def exact_view(blocks,stance,target,material):
    x,y,z=stance
    support=blocks.get((x,y-1,z))
    if not support or any((x,y+i,z) in blocks for i in range(3)) or blocks.get(target)!=material:
        raise ValueError('Changed exact view shape')
    data=[]
    for dx,dz in ((0,0),(.14,.11),(-.14,-.11)):
        eye=tuple(Fraction(str(v)) for v in (x+.5+dx,y+1.62,z+.5+dz))
        aim=tuple(Fraction(t)+Fraction(1,2) for t in target)
        ray=voxels_between(eye,aim)
        if next((p for p in (*ray,target) if p in blocks),None)!=target:
            raise ValueError('Exact wetland sightline obstructed')
        data.append(round(dist(eye,aim),3))
    return dict(stance=stance,floor=support,target=target,material=material,eyeDistances=data)


def survey(draft):
    pin(draft,DRAFT)
    with ZipFile(draft) as z:
        raw=z.read(REGION)
        if sha256(raw).hexdigest()!=NATIVE:raise ValueError('No other dry Backwater edition qualifies')
        p=json.loads(z.read('Fulgar-Backwater-Proof.json'))
    b=read_region(raw,3,1)
    reads=[exact_view(b,*LOW),exact_view(b,*HIGH)]
    paths=[list(map(tuple,x)) for x in p['separateDryPaths']]
    if (EXIT!=paths[1][0] or LOW[0] not in paths[0] or HIGH[0] not in paths[1]
            or paths[0][-1]!=paths[1][-1] or list(HIGH[1]) not in p['deflector']
            or not p['noDefault'] or p['registered'] or p['nativeWaterApplied']):
        raise ValueError('Unexpected Off draft topology')
    dry=paths[0][paths[0].index(LOW[0]):]+paths[1][paths[1].index(HIGH[0]):][::-1][1:]
    return_path=paths[1][:paths[1].index(HIGH[0])+1][::-1]
    for path in (dry,return_path):
        for x,y,z in path:
            if (x,y-1,z) not in b or any((x,y+k,z) in b for k in range(3)):
                raise ValueError('Invalid dry floor or clearance')
        for (x,y,z),(u,v,w) in zip(path,path[1:]):
            if abs(x-u)+abs(z-w)!=1 or abs(y-v)>1:raise ValueError('Invalid reciprocal path')
    avoid=[p['hunt']['bed'],p['hunt']['watch'],p['resource']['feet'],p['resource']['habitatMoss']]
    margins=[min(max(abs(x-a),abs(z-c)) for a,_,c in avoid) for x,y,z in (LOW[0],HIGH[0],EXIT)]
    if min(margins)<4:raise ValueError('Training stance encroaches actual habitat or resource')
    return dict(draft=DRAFT,region=NATIVE,readings=reads,exit=EXIT,exitFloor=b[EXIT[0],EXIT[1]-1,EXIT[2]],
                signedBetweenReadings=len(dry)-1,signedEastRetreat=len(return_path)-1,
                minDistanceFromReservedFootprints=margins,armedByDefault=False,registeredInCanonical=False,
                serverTested=False,doesNotProvide=['Poliwag','Stormfern Fiber','Herbalist rank','XP','Water','Dungeon access'])


def build(proof):
    f={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'Fulgar Backwater | Private training (OFF)'}}),
       'origins-fulgar-backwater-evidence.json':json.dumps(proof,sort_keys=True)}
    def put(k,*rows):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(rows)+'\n'
    def call(k):return f'function {NS}:{k}'
    def req(s):return f'execute unless {s} run return 0'
    def set_(var,amount):return f'scoreboard players set #{var} {CTL} {amount}'
    def xyz(p):return ' '.join(map(str,p))
    def spot(p):
        x,y,z=p
        return f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.49,nbt={{OnGround:1b}}]'
    def req_foot(p,material):
        x,y,z=p
        return (req(f'loaded {xyz(p)}'),req(f'block {x} {y-1} {z} minecraft:{material}'),
                *(req(f'block {x} {y+i} {z} minecraft:air') for i in range(3)))
    def say(text):return 'tellraw @s '+json.dumps({'text':text})
    wipe=(f'scoreboard players reset * {STAGE}',f'scoreboard players reset * {TRIGGER}')
    for event in ('tick','load'):f[f'data/minecraft/tags/function/{event}.json']=json.dumps({'values':[f'{NS}:{event}']})
    put('load',f'scoreboard objectives add {CTL} dummy',f'scoreboard objectives add {STAGE} dummy',
        f'scoreboard objectives add {TRIGGER} trigger',call('operator/disarm'))
    put('operator/disarm',set_('armed',0),set_('profile',0),set_('time',0),*wipe,'return 1')
    dimension='dimension minecraft:overworld'
    basis=tuple(req(v) for v in (dimension,CANON,PLAYER))
    elig=(*basis,req(READY),req(BOUND))
    put('operator/arm',*basis,f'execute if {READY} run return 0',
        *wipe,f'scoreboard players operation #profile {CTL} = @s owrh_id',
        f'scoreboard players set @s {STAGE} 0',set_('time',TIME),set_('armed',1),
        say('Backwater training ready. Use the lower clay reading first.'),'return 1')
    put('tick',req(READY),f'execute unless {CANON} run return run {call("operator/disarm")}',
        f'scoreboard players remove #time {CTL} 1',
        f'execute if score #time {CTL} matches ..0 run return run {call("operator/disarm")}',
        set_('seats',0),set_('session',0),
        f'execute as @a at @s if {dimension} if {PLAYER} if {BOUND} run scoreboard players add #seats {CTL} 1',
        f'execute as @a at @s if {dimension} if {PLAYER} if {BOUND} if score @s {STAGE} matches 0..2 run {set_("session",1)}',
        f'execute unless score #seats {CTL} matches 1 run return run {call("operator/disarm")}',
        f'execute unless score #session {CTL} matches 1 run return run {call("operator/disarm")}',
        f'execute as @a at @s if {dimension} if {PLAYER} if {BOUND} run {call("player")}',
        *(f'scoreboard players reset @a[scores={{{TRIGGER}={v}}}] {TRIGGER}' for v in ('1..','..-1')))
    phases=[]
    for i,r in enumerate((*proof['readings'],dict(stance=proof['exit'],floor=proof['exitFloor']))):
        stage=f'score @s {STAGE} matches {i}'
        local=spot(r['stance'])
        phases.append(f'execute if {stage} if {local} run return run {call(f"site/{i}")}')
        prompt=('Face the clay cutoff lip.','Face the broken deflector.', 'Confirm dry retreat to the east road.')[i]
        put(f'site/{i}',*elig,req(local),req(stage),
            f'execute if score @s {TRIGGER} matches 1 run return run {call(f"read/{i}")}',
            f'scoreboard players enable @s {TRIGGER}',
            'title @s actionbar '+json.dumps({'text':prompt+' /trigger '+TRIGGER}),'return 1')
        inputs=(*elig,req(local),req(stage),req(f'score @s {TRIGGER} matches 1'),*req_foot(r['stance'],r['floor']))
        if i==2:
            put('read/2',*inputs,say(MSG[i]),call('operator/disarm'),'return 1')
            continue
        t=xyz(r['target'])
        put(f'read/{i}',*inputs,req(f'loaded {t}'),req(f'block {t} minecraft:{r["material"]}'),
            set_('steps',0),set_('hit',0),
            f'execute anchored eyes positioned ^ ^ ^ anchored feet run {call(f"ray/{i}")}',
            req(f'score #hit {CTL} matches 1'),
            f'scoreboard players set @s {STAGE} {i+1}',say(MSG[i]),'return 1')
        f[f'data/{NS}/predicate/target_{i}.json']=json.dumps({'condition':'minecraft:location_check',
            'predicate':{'position':{axis:{'min':v,'max':v+1} for axis,v in zip('xyz',r['target'])}}})
        put(f'ray/{i}',req('loaded ~ ~ ~'),
            f'execute if block ~ ~ ~ minecraft:{r["material"]} align xyz positioned ~0.5 ~0.5 ~0.5 '
            f'if predicate {NS}:target_{i} run return run {call("hit")}',req('block ~ ~ ~ minecraft:air'),
            f'scoreboard players add #steps {CTL} 1',f'execute if score #steps {CTL} matches 85.. run return 0',
            f'execute positioned ^ ^ ^0.1 run return run {call(f"ray/{i}")}')
    put('hit',set_('hit',1),'return 1')
    put('player',*phases,f'scoreboard players reset @s {TRIGGER}','return 0')
    return f


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('--draft',type=Path,required=True)
    a.add_argument('--out',type=Path,required=True)
    a.add_argument('--private-off',action='store_true',required=True)
    v=a.parse_args()
    if v.out.exists() or not v.out.name.endswith('-OFF.zip'):a.error('Provide a new distinct OFF filename')
    export(build(survey(v.draft)),v.out)
