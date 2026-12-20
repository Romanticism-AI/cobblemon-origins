"""Private level 2–3 hunt and one Copper prospect on two separated old treads."""
from argparse import ArgumentParser
from hashlib import sha256
from math import cos,dist,pi,sin
from pathlib import Path
import json
import sys
from zipfile import ZipFile

W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','moltres','platform','continental','qa')]
from ashford_channel import OUTWASH,interpolate
from ashford_east_bank import BASE,REVIEW,REVIEW_ROOT
from blackglass_copper_hosts import NODES
from dove_gully_native_join import need,parse_chunk,payload,records,reconstruct,stance_graph,walk
from galespine_lee_spall import first_hit
from realm_harvest import PROFILES,item
from rushwater_private_pilot import render
from wildlife_bridge import export

CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGIONS={(-2,1):'6c407b80d2cf9254e23396fda3e9cd3fcd5bbe1cef010a155a3de27d0b878d20',
         (-3,1):'9f96e560253455413421900a386f12af0e0182fb084a0aa2dd9a8f974ab3607f',
         (-4,1):'37dcc78dbad22e8ee34700a9a878968706077bc3e2885a3f5f97fcfa481aab9b',
         (-4,2):'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db'}
NUMEL=(-1012,86,623)
QUARRY=(-1755,96,1249)
BED=(-1552,89,745)
STAND=(-1549,92,743)
NORTH=(-1541,104,722)
SOUTH=(-1540,101,752)
MINE=(-1547,96,755)
HOST=(-1547,96,756)
SUPPORT=(-1547,95,756)
NS='origins_ashford_wash'
P='oaws'
DRY={'tuff','terracotta','andesite','basalt','blackstone','polished_tuff'}
PROFILE='owz_realm=3,owpa_home=3,owpa_slot1=1,owzp_class=1..6,owzp_lv=2..3,owxw_xp_step=3,owrh_id=1..,owrh_rank=1..,owca_death=0'
PICK='minecraft:wooden_pickaxe[custom_model_data=423232,custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
OUT=item(PROFILES['moltres'],'material',1)


def read(bundle):
    sig=sha256(bundle.read_bytes()).hexdigest()
    need(sig in (BASE,REVIEW),'Unreviewed exact terrain archive')
    prefix='' if sig==BASE else REVIEW_ROOT
    b={}
    with ZipFile(bundle) as z:
        for (rx,rz),pinned in REGIONS.items():
            raw=z.read(prefix+f'region/r.{rx}.{rz}.mca')
            need(sha256(raw).hexdigest()==pinned,'Native Moltres region fingerprint changed')
            for i,packet in records(raw).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not -122<=cx<=-55 or not 31<=cz<=80:continue
                for (x,y,z0),m in parse_chunk(payload(packet),cx,cz).items():
                    p=(cx*16+x,y,cz*16+z0)
                    if -1950<=p[0]<=-875 and 510<=p[2]<=1287:b[p]=m.removeprefix('minecraft:')
    return b,sig


def measure(old):
    graph=stance_graph(old)
    bed=[(x,BED[1],z) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)]
    pins=[]
    for x,y,z in [STAND,*bed]:
        floor=old.get((x,y-1,z))
        need(floor in DRY and all((x,y+j,z) not in old for j in range(3)),'Native dry habitat pin changed')
        pins.append((x,y,z,floor))
    road=[p for p in interpolate(OUTWASH) if 710<=p[2]<=786]
    need(NORTH in road and SOUTH in road,'Not the old signed road')
    need(all(max(abs(p[0]-q[0]),abs(p[2]-q[2]))>=8 for p in bed for q in road),'Habitat crosses public road')
    eye=(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5)
    aim=(BED[0]+.5,BED[1]+.60,BED[2]+.5)
    need(first_hit(old,eye,aim) is None and 5<dist(eye,aim)<6,'Observation from exact old stance changed')
    cover=sum(first_hit(old,(BED[0]+.5,BED[1]+1.62,BED[2]+.5),
               (BED[0]+.5+15*cos(i*pi/8),BED[1]+1.62,BED[2]+.5+15*sin(i*pi/8))) is not None
               for i in range(16))
    need(cover>=9,'Expected existing sheltered ash cover')
    _,numel=walk(old,graph,NUMEL);_,quarry=walk(old,graph,QUARRY)
    need((numel[BED],quarry[BED],numel[QUARRY])==(822,1053,1857),'Existing progression pacing differs')
    occupied=frozenset(p for p in numel if dist(p,BED)<=4)
    def signed_escapes(b):
        g=stance_graph(b)
        up,u=walk(b,g,STAND,occupied)
        need(NORTH in u,'Missing independent north retreat')
        a=reconstruct(up,NORTH)
        south,v=walk(b,g,STAND,occupied|set(a[1:]))
        need(SOUTH in v,'Missing distinct south retreat')
        z=reconstruct(south,SOUTH)
        need(MINE in z,'Copper stance not on safe return')
        _,r=walk(b,g,SOUTH,occupied|set(a[1:]))
        _,t=walk(b,g,NORTH,occupied|set(z[1:]))
        need((u[NORTH],v[SOUTH],r[STAND],t[STAND])==(29,26,26,29),'Reciprocal retreat distances changed')
        return a,z
    a,z=signed_escapes(old)
    need(HOST not in old and old.get(SUPPORT)=='terracotta' and dist(HOST,BED)>=12,
         'Copper host overlaps old terrain or threat bed')
    need(old.get(MINE[0:1]+(MINE[1]-1,)+MINE[2:]) in DRY,'Copper stance not dry')
    candidate=old|{HOST:'copper_ore'}
    need(first_hit(candidate,(MINE[0]+.5,MINE[1]+1.62,MINE[2]+.5),tuple(v+.5 for v in HOST))==HOST,
         'The rooted ore proposal is not actually visible')
    need(signed_escapes(candidate)==(a,z),'Proposed ore obstructs a retreat')
    old_g,new_g=graph,stance_graph(candidate)
    for p in (road[0],NORTH,SOUTH,road[-1]):
        _,u=walk(old,old_g,p);_,v=walk(candidate,new_g,p)
        need(all(u[q]==v.get(q) for q in road),'Proposed Copper touches old road grade')
    nearest=min((numel[p],name,host,p) for name,host,p,_ in NODES if p in numel)
    return dict(bed=BED,stand=STAND,pins=pins,realm='moltres',species='cobblemon:ekans',family='F070',
        encounterLevel=3,characterBand=[2,3],numelToBedDryEdges=822,bedToCinderlineDryEdges=1053,
        unchangedDirectNumelToCinderline=1857,addedTravelViaBed=18,firstVisibleBedEyeDistance=round(dist(eye,aim),3),
        horizontalCoverHits=cover,horizontalCoverRays=16,moltresResourceROI=nearest,
        northRetreat=a,southRetreat=z,bedBlockedForBoth=True,roadDistanceChecks=4*len(road),
        copperHost=HOST,copperStanding=MINE,copperRoot=SUPPORT,copperStandingFloor=old[MINE[0],MINE[1]-1,MINE[2]],
        copperHostWhenBuilt='manual OFF placement only',copperReward='one Q1 Blackglass Copper per disposable save',
        encounterReward=False,naturalSpawn=False,capture=False,nativeRuntimeTested=False,visualStatus='HOLD pending player review')


def build(bundle,catalog,out,stock=False):
    raw=catalog.read_bytes()
    need(sha256(raw).hexdigest()==CAT,'Expected exact Stage II reviewed identity')
    row=next(v for v in json.loads(raw)['registry'] if v['id']=='F070')
    need((row['species'],row['class'],row['realms'],row['approval'])==('Ekans','Rogue',['Moltres'],'agent_reviewed'),
         'Not the provisional Moltres Ekans root')
    old,sig=read(bundle)
    proof=measure(old);proof.update(sourceSHA256=sig,catalogSHA256=CAT,defaultOff=True,nativePromotionAuthorized=False)
    files=render(proof,stand=STAND,bed=BED,species='ekans',namespace=NS,prefix=P,
                 name='Ashford lower wash',realm=3,stock=stock,level=3,extra_floor=DRY)
    def cmd(name,*lines):files[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    eligible=f'data/{NS}/function/eligible.mcfunction'
    files[eligible]=(f'execute unless entity @s[nbt={{OnGround:1b,DeathTime:0s}},scores={{{PROFILE}}}] run return 0\n'
                     'execute unless score #armed owpa_gate matches 1 run return 0\n'+files[eligible])
    copper(files,proof,stock)
    export(files,out)
    return proof


def copper(files,proof,stock):
    def fn(n,*lines):files[f'data/{NS}/function/{n}.mcfunction']='\n'.join(lines)+'\n'
    def call(n):return f'function {NS}:{n}'
    def guard(c):return f'execute unless {c} run return 0'
    def pt(q):return ' '.join(map(str,q))
    def score(w,q,v):return f'score {w} {P}_{q} matches {v}'
    gate=score('#ore','oregate',1)
    put=lambda w,q,v:f'scoreboard players set {w} {P}_{q} {v}'
    add=lambda w,q,v:f'scoreboard players add {w} {P}_{q} {v}'
    core=[guard('score #armed owca_gate matches 1'),guard('score #armed owpa_gate matches 1')]
    dry=[guard(f'loaded {pt(HOST)}'),guard(f'block {pt(SUPPORT)} minecraft:terracotta'),
         guard(f'block {MINE[0]} {MINE[1]-1} {MINE[2]} minecraft:{proof["copperStandingFloor"]}'),
         *(guard(f'block {MINE[0]} {MINE[1]+i} {MINE[2]} minecraft:air') for i in range(3))]
    scope=f'gamemode=adventure,tag=owxt.issued,tag=owrh.issued3,tag={P}.opt_in,nbt={{OnGround:1b,DeathTime:0s}},nbt=!{{Health:0.0f}},scores={{{PROFILE}}}'
    x,y,z=MINE
    near=f'{scope},x={x+.5},y={y},z={z+.5},distance=..0.60'
    if not stock:
        fn('operator/place_ore',*core,guard('dimension minecraft:overworld'),*dry,
          guard(f'block {pt(HOST)} minecraft:air'),f'setblock {pt(HOST)} minecraft:copper_ore','return 1')
    fn('operator/arm_ore',*core,guard('dimension minecraft:overworld'),*dry,
       guard(f'block {pt(HOST)} minecraft:copper_ore'),guard(score('#ore','orepaid',0)),
       put('#ore','oregate',1),'return 1')
    fn('operator/disarm_ore',put('#ore','oregate',0),put('#ore','orelease',0),put('#ore','oreowner',0),
       put('#ore','orehits',0),f'scoreboard players reset * {P}_orehit','return 1')
    fn('ore/drop_stale',put('#ore','orelease',0),put('#ore','oreowner',0),put('#ore','orehits',0),'return 0')
    fn('ore/tick',guard(gate),
       f'execute unless score #armed owca_gate matches 1 run return run '+call('operator/disarm_ore'),
       f'execute unless score #armed owpa_gate matches 1 run return run '+call('operator/disarm_ore'),
       f'execute if {score("#ore","orelease","1..")} run scoreboard players remove #ore {P}_orelease 1',
       f'execute if {score("#ore","orelease",0)} run '+put('#ore','oreowner',0),
       f'execute if {score("#ore","orelease",0)} run '+put('#ore','orehits',0),
       f'execute as @a[{near}] at @s if dimension minecraft:overworld run '+call('ore/player'),
       f'scoreboard players reset @a[scores={{{P}_orehit=1..}}] {P}_orehit',
       f'scoreboard players reset @a[scores={{{P}_orehit=..-1}}] {P}_orehit')
    fn('ore/player',*dry,guard(f'block {pt(HOST)} minecraft:copper_ore'),
       f'execute unless entity @s[tag={P}.ore_hint] run tellraw @s {{"text":"Copper prospect: face the exposed ore and use /trigger {P}_orehit three times with your issued Ashford Pick. Stay on this tread."}}',
       f'tag @s add {P}.ore_hint',
       f'execute if {score("@s","orehit",1)} run '+call('ore/hit'),
       put('@s','orehit',0),f'scoreboard players enable @s {P}_orehit')
    fn('ore/hit',guard(gate),*core,guard('dimension minecraft:overworld'),guard('entity @s['+near+']'),
       guard(score('@s','orehit',1)),*dry,guard(f'block {pt(HOST)} minecraft:copper_ore'),
       guard(f'items entity @s weapon.mainhand {PICK}'),guard('score @s owrh_uses3 matches 1..'),
       guard(score('#ore','orepaid',0)),
       f'execute if {score("#ore","oreowner","1..")} unless score #ore {P}_oreowner = @s owrh_id run return 0',
       *(f'execute if score #ore {P}_oreowner = @s owrh_id unless score @s {P}_{stamp} = @s {P}_{counter} run return run '+call('ore/drop_stale')
         for stamp,counter in (('orelife','death'),('orejoin','leave'))),
       put('#ore','oreray',0),
       f'execute store result score #ore {P}_oreaim anchored eyes positioned ^ ^ ^0.20 anchored feet run '+call('ore/ray'),
       guard(score('#ore','oreaim',1)),guard(score('@s','orecool',0)),
       put('@s','orecool',6),
       *(f'scoreboard players operation @s {P}_{stamp} = @s {P}_{counter}'
         for stamp,counter in (('orelife','death'),('orejoin','leave'))),
       f'scoreboard players operation #ore {P}_oreowner = @s owrh_id',put('#ore','orelease',160),
       f'execute if {score("#ore","orehits",2)} run return run '+call('ore/pay'),
       add('#ore','orehits',1),'scoreboard players remove @s owrh_uses3 1','return 1')
    fn('ore/ray',guard('loaded ~ ~ ~'),
       f'execute if predicate {NS}:ore_face if block ~ ~ ~ minecraft:copper_ore run return 1',
       'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
       add('#ore','oreray',1),guard(score('#ore','oreray','..17')),
       'execute positioned ^ ^ ^0.20 run return run '+call('ore/ray'))
    slots=[f'{k}.{v}' for k,n in (('hotbar',9),('inventory',27)) for v in range(n)]
    insert=() if stock else tuple(
       f'execute if {score("@s","oreok",0)} unless items entity @s {slot} * '
       f'store success score @s {P}_oreok run item replace entity @s {slot} with {OUT} 1'
       for slot in slots)
    fn('ore/pay',guard(gate),*core,guard(f'entity @s[{near}]'),
       guard('dimension minecraft:overworld'),guard(f'items entity @s weapon.mainhand {PICK}'),
       guard('score @s owrh_uses3 matches 1..'),guard(score('#ore','orepaid',0)),
       guard(f'score #ore {P}_oreowner = @s owrh_id'),guard(score('#ore','orehits',2)),*dry,
       guard(f'block {pt(HOST)} minecraft:copper_ore'),put('@s','oreok',0),*insert,
       f'execute unless {score("@s","oreok",1)} run return run tellraw @s {{"text":"Free an inventory slot; the final swing did not spend a use."}}',
       put('#ore','orepaid',1),'scoreboard players remove @s owrh_uses3 1',
       f'tellraw @s {{"text":"One Blackglass Copper sample recorded. Follow the old south tread back uphill; the wash hunt is separate."}}',
       call('operator/disarm_ore'),'return 1')
    bounds={'condition':'minecraft:location_check','predicate':
        {'position':{axis:{'min':v,'max':v+.999999} for axis,v in zip('xyz',HOST)}}}
    files[f'data/{NS}/predicate/ore_face.json']=json.dumps(bounds,separators=(',',':'))+'\n'
    pref=f'data/{NS}/function/'
    criteria={'orehit':'trigger','death':'deathCount','leave':'minecraft.custom:minecraft.leave_game'}
    files[pref+'load.mcfunction']+=''.join(f'scoreboard objectives add {P}_{k} {criteria.get(k,"dummy")}\n'
      for k in ('oregate','orehits','oreowner','orelease','orepaid','orehit','orecool','oreok','oreray','oreaim',
                'orelife','orejoin','death','leave'))
    files[pref+'load.mcfunction']+=add('#ore','orepaid',0)+'\n'+call('operator/disarm_ore')+'\n'
    # Add before the hunt gate's early return; the two activities are independent.
    files[pref+'tick.mcfunction']=(f'execute if {gate} as @a[scores={{{P}_orecool=1..}}] run scoreboard players remove @s {P}_orecool 1\n'
        +call('ore/tick')+'\n'+files[pref+'tick.mcfunction'])
    files[pref+'ore/player.mcfunction']=''.join(add('@s',k,0)+'\n' for k in ('orecool','death','leave'))+files[pref+'ore/player.mcfunction']


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('terrain','catalog','out'):
        p.add_argument(n,type=Path)
    p.add_argument('--parser-fixture',action='store_true')
    a=p.parse_args()
    if a.parser_fixture and not a.out.name.endswith('DO-NOT-INSTALL.zip'):
        p.error('Separate DO-NOT-INSTALL fixture required')
    print(json.dumps(build(a.terrain,a.catalog,a.out,a.parser_fixture),indent=2))
