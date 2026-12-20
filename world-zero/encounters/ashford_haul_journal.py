"""Opt-in walk/read/hand-in before Cinderline, bound to exact old native terrain."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
from itertools import product
from math import dist,floor
from pathlib import Path
import json
import sys
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD / p) for p in ('','moltres','platform','continental','qa')]
from ashford_channel import COUNTERSHELF,END,OUTWASH,interpolate
from ashford_east_bank import BASE,REVIEW,REVIEW_ROOT
from dove_gully_native_join import need,parse_chunk,payload,records,stance_graph,walk
from galespine_lee_spall import first_hit

NS='origins_ashford_haul'
REGIONS={
    (-4,1):'37dcc78dbad22e8ee34700a9a878968706077bc3e2885a3f5f97fcfa481aab9b',
    (-4,2):'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db',
}
BOUNDS=(-1945,-1660,959,1262)
BEGIN=COUNTERSHELF[0]
ARRIVAL=END
APRON_FACE=(-1786,91,1254)  # Existing west-facing calcite; same backing as private apron lettering.
APRON_STANDS=tuple(((x,89,1254),material) for x,material in
                   ((-1795,'tuff'),(-1794,'andesite'),(-1793,'andesite'),
                    (-1792,'andesite'),(-1791,'andesite')))
STATIONS={
 'lower':(COUNTERSHELF[1],(-1702,89,980),'polished_tuff'),
 'upper':(COUNTERSHELF[4],(-1783,91,992),'andesite'),
}
ORDER=(BEGIN,*(v[0] for v in STATIONS.values()),COUNTERSHELF[-1],ARRIVAL)
KEYS=('ctl','action','ttl','stage','guide','done','deaths','death','leaves','leave')
S={k:'oahj_'+k for k in (*KEYS,'notice')}
CLEAN=('action','ttl','stage','guide','death','leave')
PROFILE='owz_realm=3,owpa_home=3,owpa_slot1=1,owzp_class=1..6,owzp_lv=2..10,owxw_xp_step=3,owca_death=0'
ZONE='x=-1945,y=71,z=959,dx=285,dy=69,dz=303'
AUTH=('owca_gate','owpa_gate')
LEASE=12*60*20


def read(bundle):
    need(bundle.is_file() and not bundle.is_symlink(),'Expected regular canonical review archive')
    digest=sha256(bundle.read_bytes()).hexdigest()
    need(digest in (BASE,REVIEW),'Unreviewed Ashford route archive')
    prefix='' if digest==BASE else REVIEW_ROOT
    blocks={}
    x0,x1,z0,z1=BOUNDS
    with ZipFile(bundle) as src:
        for (rx,rz),signed in REGIONS.items():
            raw=src.read(prefix+f'region/r.{rx}.{rz}.mca')
            need(sha256(raw).hexdigest()==signed,'Ashford region bytes differ')
            for i,packet in records(raw).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not x0//16<=cx<=x1//16 or not z0//16<=cz<=z1//16:
                    continue
                for (x,y,z),material in parse_chunk(payload(packet),cx,cz).items():
                    p=(16*cx+x,y,16*cz+z)
                    if x0<=p[0]<=x1 and z0<=p[2]<=z1:
                        blocks[p]=material.removeprefix('minecraft:')
    return blocks,digest


def sample(blocks,eye,aim):
    length=dist(eye,aim)
    if length<=0:return None
    return next((p for i in range(1,46)
                 if (p:=tuple(floor(a+(b-a)*i*.2/length) for a,b in zip(eye,aim))) in blocks),
                None)


def inspect(blocks):
    stance=stance_graph(blocks)
    need(all(p[1] in stance.get(p[::2],()) for p in ORDER),'A signed haul-road stop is missing')
    need(all(blocks.get((p[0],p[1]-1,p[2]))=='andesite' for p in (BEGIN,ARRIVAL)),
         "Existing start or apron's exact floor changed")
    readings={}
    for key,(p,target,support) in STATIONS.items():
        x,y,z=p
        need(blocks.get((x,y-1,z))==support and all((x,y+i,z) not in blocks for i in range(3)),
             'Reading needs the old standing surface and unobstructed headroom')
        eye=(x+.5,y+1.62,z+.5)
        aim=tuple(q+.5 for q in target)
        away=tuple(2*a-b for a,b in zip(eye,aim))
        need(blocks.get(target)=='calcite' and 1<dist(eye,aim)<9 and first_hit(blocks,eye,aim)==target
             and sample(blocks,eye,aim)==target and sample(blocks,eye,away)!=target,
             'Expected first-visible calcite survey face')
        # A visible seam is not a one-block aiming riddle. Bound it to a
        # connected set of exposed cells around the signed center, with
        # every accepted point first visible in the runtime ray model.
        tx,ty,tz=target
        exposed=set()
        for a in range(tx-2,tx+3):
            for b in range(max(y+1,ty-2),ty+3):
                for c in range(tz-2,tz+3):
                    q=(a,b,c)
                    at=tuple(v+.5 for v in q)
                    if (blocks.get(q)=='calcite' and dist(eye,at)<9 and
                            first_hit(blocks,eye,at)==q and sample(blocks,eye,at)==q):
                        exposed.add(q)
        face={target};todo=deque([target])
        while todo:
            a,b,c=todo.popleft()
            # Adjacent stepped exposed faces can meet at an edge/corner.
            for dx,dy,dz in product((-1,0,1),repeat=3):
                q=(a+dx,b+dy,c+dz)
                if q in exposed and q not in face:
                    face.add(q);todo.append(q)
        need(3<=len(face)<=30,'Survey face not a usable visible cluster')
        readings[key]=dict(feet=p,center=target,face=sorted(face),floor=support,
                           eyeDistance=round(dist(eye,aim),3),requiresFaceFirst=True)
    paths={}
    new_main=interpolate(OUTWASH)
    first,last=new_main.index(BEGIN),new_main.index(ARRIVAL)
    intended=set(interpolate(COUNTERSHELF))
    need(all(p in intended and p not in new_main for p,_,_ in STATIONS.values()),
         'Both reads must be on the genuine optional shelf')
    proof_points=set(new_main[first:last+1])|intended
    need(all(p[1] in stance.get(p[::2],()) for p in proof_points),'Old ordinary road or shelf left the route')
    for start,finish in zip(ORDER,ORDER[1:]):
        _,a=walk(blocks,stance,start);_,b=walk(blocks,stance,finish)
        need(finish in a and start in b and a[finish]==b[start],'Existing haul paths are not reciprocal')
        paths[f'{start}->{finish}']=a[finish]
    return dict(schema='origins/ashford-haul-journal/1',stops=ORDER,readings=readings,reciprocalDrySteps=paths,
                protectedCanonicalStances=len(proof_points),geometryWrites=False,activeByDefault=False,
                persistentResult='own haul journal complete only',grantsXP=False,grantsLoot=False,
                gatesDungeon=False,requiresAuthenticatedClientForPlayProof=True)


def apron_proof(old):
    ground=stance_graph(old)
    _,d=walk(old,ground,ARRIVAL)
    need(old.get(APRON_FACE)=='calcite' and (-1787,91,1254) not in old,
         'Cannot identify west face of the original Quarry Apron')
    sights=[]
    for p,mat in APRON_STANDS:
        x,y,z=p
        need(p in d and d[p]==abs(ARRIVAL[0]-x) and old.get((x,y-1,z))==mat
             and all((x,y+i,z) not in old for i in range(3)),
             'Arrival notice seat is not on the original dry tread')
        eye=(x+.5,y+1.62,z+.5)
        samples=tuple((-1785.99,v,1254.5+w) for v in (91.2,91.5,91.8) for w in (-.28,0.,.28))
        need(all(first_hit(old,eye,q)==APRON_FACE for q in samples),'Apron cue obstructed from prior road')
        sights.append(dict(feet=p,floor=mat,westFaceSamples=len(samples),dryMovesFromOriginalArrival=d[p]))
    return dict(existingCalciteFace=APRON_FACE,facing='east from the lower dry apron',
                standingEyes=sights,drawsWorldGeometry=False,scheduledEntityPlacement=False,
                notification='player-specific tappable chat, once per eligible draft')


def manifests(bundle, *, apron_wayfinding=False):
    old,digest=read(bundle)
    proof=inspect(old)
    proof.update(sourceSHA256=digest,sourceRegions={f'r.{x}.{z}.mca':v for (x,z),v in REGIONS.items()})
    if apron_wayfinding:proof['outdoorApronCue']=apron_proof(old)
    keys=(*KEYS,'notice') if apron_wayfinding else KEYS
    cleanup=(*CLEAN,'notice') if apron_wayfinding else CLEAN
    files={}
    def obj(path,doc):
        files[path]=(json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    def fn(path,*cmd):
        files[f'data/{NS}/function/{path}.mcfunction']=('\n'.join(cmd)+'\n').encode()
    def ref(path):return f'function {NS}:{path}'
    def req(test):return f'execute unless {test} run return 0'
    def val(k,o='@s'):return f'{o} {S[k]}'
    def is_(k,r,o='@s'):return f'score {val(k,o)} matches {r}'
    def put(k,v,o='@s'):return f'scoreboard players set {val(k,o)} {v}'
    def add(k,v,o='@s'):return f'scoreboard players add {val(k,o)} {v}'
    def copy(a,b):return f'scoreboard players operation {val(a)} = {val(b)}'
    def say(t,c='aqua'):return 'tellraw @s '+json.dumps({'text':t,'color':c},ensure_ascii=False)
    def link(t,n):return {'text':t,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {S["action"]} set {n}'}}
    def chat(*p):return 'tellraw @s '+json.dumps(p,ensure_ascii=False,separators=(',',':'))
    def clear(who):return [f'scoreboard players reset {val(k,who)}' for k in cleanup]
    def scope(who,zone=False):
        return f'{who}[gamemode=adventure,nbt={{DeathTime:0s}},nbt=!{{Health:0.0f}},scores={{{PROFILE}}}'+(','+ZONE if zone else '')+']'
    def standing(p,mat,radius=.44):
        x,y,z=p
        return (req(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..{radius},nbt={{OnGround:1b,DeathTime:0s}},nbt=!{{Health:0.0f}}]'),
                req(f'loaded {x} {y} {z}'),req(f'block {x} {y-1} {z} minecraft:{mat}'),
                *(req(f'block {x} {y+i} {z} minecraft:air') for i in range(3)))
    def seat(p,radius=.44):
        x,y,z=p
        return f'entity @s[x={x+.5},y={y},z={z+.5},distance=..{radius}]'
    core=[f'score #armed {x} matches 1' for x in AUTH]
    obj('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS Ashford Haul Journal (private OFF)'}})
    obj('origins-ashford-haul-evidence.json',proof)
    for tag in ('load','tick'):
        obj(f'data/minecraft/tags/function/{tag}.json',{'values':[f'{NS}:{tag}']})
    kinds={'action':'trigger','deaths':'deathCount','leaves':'minecraft.custom:minecraft.leave_game'}
    fn('load',*(f'scoreboard objectives add {S[k]} {kinds.get(k,"dummy")}' for k in keys),ref('operator/disarm'))
    fn('operator/disarm',put('ctl',0,'#armed'),*clear('*'), 'return 1')
    fn('operator/arm',*(req(q) for q in core),*clear('*'),put('ctl',1,'#armed'),'return 1')
    fn('tick',req(is_('ctl',1,'#armed')),
       *(f'execute unless {q} run return run '+ref('operator/disarm') for q in core),
       f'execute as @a[scores={{{S["guide"]}=1}}] at @s run '+ref('expire'),
       f'execute as {scope("@a",True)} at @s if dimension minecraft:overworld run '+ref('actor'))
    fn('expire',
       'execute unless dimension minecraft:overworld run return run '+ref('invalidate'),
       f'execute unless entity {scope("@s",True)} run return run '+ref('invalidate'),
       *(f'execute unless score {val(s)} = {val(c)} run return run '+ref('invalidate')
         for s,c in (('leave','leaves'),('death','deaths'))),
       f'execute if {is_("ttl","1..")} run '+f'scoreboard players remove {val("ttl")} 1',
       f'execute if {is_("ttl",0)} run return run '+ref('invalidate'),'return 1')
    fn('invalidate',*clear('@s'),'return 1')
    x,y,z=BEGIN
    start_near=f'entity @s[x={x+.5},y={y},z={z+.5},distance=..5]'
    fn('actor',
       f'execute if {start_near} unless {is_("guide",1)} run '+ref('guide'),
       *((f'execute if {is_("stage",3)} if {is_("ttl","1..")} unless {is_("notice",1)} run '+ref('apron/notice'),)
         if apron_wayfinding else ()),
       *(f'execute if {is_("action",n)} run '+ref(p) for n,p in
         ((1,'start'),(2,'read'),(3,'finish'),(5,'status'),(9,'invalidate'))),
       put('action',0),f'scoreboard players enable @s {S["action"]}')
    fn('guide',add('deaths',0),add('leaves',0),copy('leave','leaves'),copy('death','deaths'),
       put('guide',1),ref('status'),'return 1')
    fn('status',
       f'execute if {is_("done",1)} run return run '+ref('brief'),
       f'execute if {is_("stage",3)} run return run '+chat(
         {'text':('Both faces logged. Take the ordinary road to Cinderline. Stop on the lower stone tread facing the pale crossband, before the left uphill turn. '
                   if apron_wayfinding else 'Both faces logged. Return to the ordinary road and go to the Cinderline exterior arrival (-1792 / 89 / 1254). ')},
         link('[File journal]',3)),
       f'execute if {is_("stage",2)} run return run '+chat(
         {'text':'Follow the shelf west to the descent shoulder (-1777 / 89 / 992). Look due west at the pale edge of the cut. '},link('[Read Pale Cut]',2)),
       f'execute if {is_("stage",1)} run return run '+chat(
         {'text':'Take the higher northwest fork. At (-1700 / 87 / 973), look back south at the pale face below the shelf. '},link('[Read Lower Face]',2)),
       chat({'text':'Ashford Haul Journal: two route readings and an exterior Cinderline hand-in. The ordinary road stays open. '},
            link('[Begin at fork]',1),{'text':' '},link('[Repeat directions]',5)))
    fn('start',f'execute if {is_("done",1)} run return run '+ref('brief'),
       f'execute if {is_("stage","1..")} run return run '+ref('status'),
       f'execute unless {seat(BEGIN)} run return run '+say('Begin on the old fork tread (-1683 / 82 / 994).','yellow'),
       *standing(BEGIN,'andesite'),add('deaths',0),add('leaves',0),copy('leave','leaves'),copy('death','deaths'),
       put('guide',1),put('stage',1),put('ttl',LEASE),ref('status'),'return 1')
    fn('read',req(is_('ttl','1..')),
       *[f'execute if {is_("stage",n)} if {seat(p)} run return run '+ref('read/'+name)
          for n,(name,(p,_,_)) in enumerate(STATIONS.items(),1)],ref('status'))
    for n,(name,(p,target,mat)) in enumerate(STATIONS.items(),1):
        xx=' '.join(map(str,target))
        face=proof['readings'][name]['face']
        obj(f'data/{NS}/predicate/{name}.json',{'condition':'minecraft:any_of','terms':[
            {'condition':'minecraft:location_check','predicate':
             {'position':{ax:{'min':v,'max':v+.999999} for ax,v in zip('xyz',q)}}} for q in face]})
        fn('read/'+name,*standing(p,mat),req(f'block {xx} minecraft:calcite'),
           put('ctl',0,'#ray'),
           f'execute store result score {val("ctl","#hit")} anchored eyes positioned ^ ^ ^0.20 anchored feet run '+ref('ray/'+name),
           f'execute unless {is_("ctl",1,"#hit")} run return run '+say('The pale survey face must be the first block in view.','yellow'),
           put('stage',n+1),ref('status'),'return 1')
        fn('ray/'+name,req('loaded ~ ~ ~'),
           f'execute if predicate {NS}:{name} if block ~ ~ ~ minecraft:calcite run return 1',
           'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
           add('ctl',1,'#ray'),req(is_('ctl','..44','#ray')),
           'execute positioned ^ ^ ^0.20 run return run '+ref('ray/'+name))
    base_finish=(f'execute if {is_("done",1)} run return run '+ref('brief'),
                 f'execute unless {is_("stage",3)} run return run '+ref('status'),req(is_('ttl','1..')))
    if apron_wayfinding:
        physical=(req('loaded -1786 91 1254'),req('block -1786 91 1254 minecraft:calcite'),
                  req('block -1787 91 1254 minecraft:air'))
        fn('apron/notice',*physical,*(
            f'execute if {seat(p,.52)} run return run '+ref(f'apron/check/{i}')
            for i,(p,_) in enumerate(APRON_STANDS)))
        for i,(p,mat) in enumerate(APRON_STANDS):
            fn(f'apron/check/{i}',*standing(p,mat,.52),put('notice',1),
               chat({'text':'Cinderline Quarry · lower apron. Face the pale crossband along the rock wall. You can file here before climbing. '},
                    link('[File the Haul Journal]',3)),'return 1')
            fn(f'apron/file/{i}',*standing(p,mat,.52),put('done',1),*clear('@s'),ref('brief'),'return 1')
        fn('finish',*base_finish,*physical,*(
            f'execute if {seat(p,.52)} run return run '+ref(f'apron/file/{i}')
            for i,(p,_) in enumerate(APRON_STANDS)),ref('status'))
    else:
        fn('finish',*base_finish,f'execute unless {seat(ARRIVAL)} run return run '+ref('status'),
           *standing(ARRIVAL,'andesite'),put('done',1),*clear('@s'),ref('brief'),'return 1')
    fn('brief',say('Ashford Haul Journal filed. Cinderline note: the pale quarry intake is not the high return. If you take the survey inside, look for the cyan mark along the upper gallery. No dungeon clear was granted.','green'),'return 1')
    return files,proof


def build(bundle,output, *, apron_wayfinding=False):
    files,proof=manifests(bundle,apron_wayfinding=apron_wayfinding)
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=9) as archive:
        for name,data in sorted(files.items()):
            item=ZipInfo(name,(2024,1,1,0,0,0));item.compress_type=ZIP_DEFLATED
            archive.writestr(item,data)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('bundle',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--apron-wayfinding',action='store_true')
    a=p.parse_args()
    print(json.dumps(build(a.bundle,a.output,apron_wayfinding=a.apron_wayfinding),indent=2))
