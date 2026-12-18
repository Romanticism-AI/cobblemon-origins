"""Private OFF Outwash Maintenance Survey for the original exact native field."""
from argparse import ArgumentParser
from itertools import combinations
import json
from math import dist, floor
from pathlib import Path
from zipfile import ZipFile
from emberwell_overflow import REGION, REGION_SOURCE, WORLD, HOST, read, digest, pinned, req, walk, zip_item
from galespine_lee_spall import first_hit

SOURCE='72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
NATIVE='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
NS='origins_outwash_survey'
CTL='oows_ctl'; INPUT='oows_survey'; AGE='oows_age'
LOW='oows_low'; HIGH='oows_high'; DONE='oows_done'
LEAVE='oows_leave'; JOINSTAMP='oows_lstamp'; DEATH='oows_death'; DEATHSTAMP='oows_dstamp'
GUIDE='oows_guide'
WINDOW=16*60*20
COURT=(-896,104,673)
STATIONS={
    'court':(COURT,'polished_tuff',None,None),
    'weir':((-864,87,757),'tuff',(-866,90,759),'copper_block'),
    'rim':((-799,108,752),'polished_tuff',(-806,111,757),'blackstone'),
}
PROFILE='owz_realm=3,owpa_home=3,owpa_slot1=1,owzp_class=1..5,owzp_lv=1..10,owca_death=0'
CORE=['score #armed owca_gate matches 1','score #armed owpa_gate matches 1']
ZONE='x=-930,y=76,z=646,dx=156,dy=45,dz=181'

def sampled_runtime_ray(blocks,eye,aim):
    length=dist(eye,aim)
    for step in range(1,50):
        cell=tuple(floor(a+(b-a)*step*.20/length) for a,b in zip(eye,aim))
        if cell in blocks:return cell
    return None


def inspect(host,field):
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:
        _,old=read(pinned(z.read(WORLD+'/'+REGION),REGION_SOURCE))
    pinned(field.read_bytes(),SOURCE)
    with ZipFile(field) as z:
        _,b=read(pinned(z.read(REGION),NATIVE))
        trail=json.loads(z.read('Cistern-Outwash-Proof.json'))['trails']
    req(all(b.get(p)==m for p,m in old.items()),'prior Emberwell or Scoria changed')
    req(list(STATIONS['weir'][0]) in trail[2] and list(STATIONS['rim'][0]) in trail[3],
        'station not on lower/upper signed centerline')
    req(old.get((COURT[0],COURT[1]-1,COURT[2]))==STATIONS['court'][1],'not old Emberwell')
    sights={}
    for k,(stance,floor,target,material) in STATIONS.items():
        x,y,z=stance
        req(b.get((x,y-1,z))==floor and all((x,y+i,z) not in b for i in range(3)),f'{k}: stance is not dry/clear')
        if target is None:continue
        eye=(x+.5,y+1.62,z+.5)
        aim=tuple(q+.5 for q in target)
        away=tuple(2*p-q for p,q in zip(eye,aim))
        req(target not in old and b.get(target)==material,'target missing or in old terrain')
        req(dist(eye,aim)<9.5 and first_hit(b,eye,aim)==target and first_hit(b,eye,away)!=target
            and sampled_runtime_ray(b,eye,aim)==target and sampled_runtime_ray(b,eye,away)!=target,
            'invalid ray witnesses')
        sights[k]={'floor':floor,'feet':stance,'eye':eye,'block':target,'material':material,
                   'distanceMeters':round(dist(eye,aim),3),'firstHit':target,'runtimeStepParity':True,'lookAwayFails':True}
    for path in trail:
        for reverse in (path,path[::-1]):
            req(all((x,y-1,z) in b and all((x,y+i,z) not in b for i in range(3))
                    for x,y,z in reverse),'signed floor / headroom')
            req(all(abs(x-a)+abs(z-c)==1 and abs(y-h)<=1 and
                    (x,min(y,h)+2,z) not in b and (a,min(y,h)+2,c) not in b
                    for (x,y,z),(a,h,c) in zip(reverse,reverse[1:])),'signed edge collision')
    paths={}
    for a,c in combinations(STATIONS,2):
        u,v=STATIONS[a][0],STATIONS[c][0]
        steps=[len(walk(b,u,v))-1,len(walk(b,v,u))-1]
        req(steps[0]==steps[1] and steps[0]>0,'invalid reciprocal connection')
        paths[f'{a}:{c}']=steps[0]
    return {'schema':'origins/private-outwash-maintenance-survey/1','source':SOURCE,'nativeRegion':NATIVE,
            'priorRehearsal':HOST,'courtFeet':COURT,'witnesses':sights,'reciprocalDryGeometrySteps':paths,
            'signedEdges':[len(p)-1 for p in trail],'eligible':PROFILE,'secondsLease':WINDOW//20,
            'defaultOff':True,'reward':'persistent survey log flag only; no XP, loot or currency',
            'runtimeStarted':False}

def compile_pack(host,field):
    evidence=inspect(host,field)
    out={}
    def put(path,doc):out[path]=(json.dumps(doc,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()
    def fn(path,*cmds):out[f'data/{NS}/function/{path}.mcfunction']=('\n'.join(cmds)+'\n').encode()
    def ref(path):return f'function {NS}:{path}'
    def msg(text):return 'tellraw @s '+json.dumps({'text':text,'color':'gold'},separators=(',',':'))
    def link(text,n):return {'text':text,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {n}'}}
    def chat(*parts):return 'tellraw @s '+json.dumps(parts,separators=(',',':'))
    def s(holder,obj,n):return f'score {holder} {obj} matches {n}'
    def set_(obj,value,owner='@s'):return f'scoreboard players set {owner} {obj} {value}'
    def cp(a,b,aj='@s',bj='@s'):return f'scoreboard players operation {aj} {a} = {bj} {b}'
    def require(test):return f'execute unless {test} run return 0'
    def refuse(test,text):return f'execute unless {test} run return run '+msg(text)
    def selector(who,extra='',ground=False):
        nbt='DeathTime:0s'+(',OnGround:1b' if ground else '')
        return f'{who}[gamemode=adventure,scores={{{PROFILE}}},nbt={{{nbt}}}'+(','+extra if extra else '')+']'
    def loc(p,r):return f'x={p[0]+.5},y={p[1]},z={p[2]+.5},distance=..{r}'
    def eraser(who):
        return [f'scoreboard players reset {who} {o}' for o in (AGE,LOW,HIGH,JOINSTAMP,DEATHSTAMP,INPUT,GUIDE)]
    put('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS Outwash Maintenance Survey - private OFF'}})
    put('origins-outwash-survey-evidence.json',evidence)
    for k in ('load','tick'):
        put(f'data/minecraft/tags/function/{k}.json',{'values':[f'{NS}:{k}']})
    fn('load',*(f'scoreboard objectives add {o} {kind}' for o,kind in
       [(CTL,'dummy'),(INPUT,'trigger'),(AGE,'dummy'),(LOW,'dummy'),(HIGH,'dummy'),
        (DONE,'dummy'),(LEAVE,'minecraft.custom:minecraft.leave_game'),(DEATH,'deathCount'),
        (JOINSTAMP,'dummy'),(DEATHSTAMP,'dummy'),(GUIDE,'dummy')]),ref('operator/disarm'))
    fn('operator/arm',*(require(q) for q in CORE),*eraser('*'),set_(CTL,1,'#armed'),'return 1')
    fn('operator/disarm',set_(CTL,0,'#armed'),*eraser('*'),'return 1')
    fn('tick',require(s('#armed',CTL,1)),
       *(f'execute unless {q} run return run '+ref('operator/disarm') for q in CORE),
       f'execute as @a[scores={{{AGE}=1..}}] at @s run '+ref('lease'),
       f'execute as {selector("@a",ZONE)} at @s if dimension minecraft:overworld run '+ref('nearby'))
    fn('lease',
       f'execute unless dimension minecraft:overworld run return run '+ref('stale'),
       f'execute unless entity '+selector('@s')+' run return run '+ref('stale'),
       *(f'execute unless score @s {stamp} = @s {counter} run return run '+ref('stale')
         for stamp,counter in ((JOINSTAMP,LEAVE),(DEATHSTAMP,DEATH))),
       f'scoreboard players remove @s {AGE} 1',
       f'execute if score @s {AGE} matches ..0 run return run '+ref('stale'))
    fn('stale',*eraser('@s'),msg('Field notes expired or were interrupted. Start a fresh survey at Emberwell Court.'),'return 0')
    fn('nearby',
       f'execute unless {s("@s",GUIDE,1)} if entity @s[{loc(COURT,4)}] run '+ref('guide'),
       f'scoreboard players enable @s {INPUT}',
       f'execute if score @s {INPUT} matches ..-1 run '+ref('input'),
       f'execute if score @s {INPUT} matches 1.. run '+ref('input'),
       f'scoreboard players enable @s {INPUT}')
    fn('guide',set_(GUIDE,1),chat({'text':'Outwash Maintenance Survey. From the Emberwell arrival tile, begin an inspection; completed surveys stay logged.'},
       link(' [Begin]',1),link(' [Stations / status]',5)))
    fn('input',cp(CTL,INPUT,'#input'),set_(INPUT,0),
       *(f'execute if {s("#input",CTL,n)} run return run '+ref(path) for n,path in
         [(1,'begin'),(2,'read/weir'),(3,'read/rim'),(4,'submit'),(5,'status'),(9,'cancel')]),
       msg('Unknown survey action. Use [Stations / status] near Emberwell Court.'),'return 0')
    fn('status',f'execute if {s("@s",DONE,1)} run return run '+msg('Your Outwash Maintenance Survey is already logged.'),
       chat({'text':'Split Weir: use the lower overflow tread at -864 / 87 / 757, facing the near-side copper block high on the masonry. High Rim: use the upper ledge at -799 / 108 / 752; look toward the dark crest at -806 / 111 / 757. Either order works. Return to the Emberwell arrival tile to submit.'},
            link(' [Read Weir]',2),link(' [Read Rim]',3),link(' [Submit at court]',4),link(' [Cancel draft]',9)),
       *(f'execute if {s("@s",o,1)} run '+msg(text) for o,text in
         [(LOW,'Split Weir recorded.'),(HIGH,'High Rim recorded.')]))
    ft=lambda name:f'function {NS}:witness/{name}'
    already=f'execute if {s("@s",DONE,1)} run return run '+msg('One survey per adventurer. Yours is already logged.')
    fn('begin',already,refuse(ft('court'),'Stand centered on the arrival tile at Emberwell Court.'),
       f'execute if {s("@s",AGE,"1..")} run return run '+ref('status'),
       f'scoreboard players add @s {LEAVE} 0',f'scoreboard players add @s {DEATH} 0',
       cp(JOINSTAMP,LEAVE),cp(DEATHSTAMP,DEATH),set_(AGE,WINDOW),set_(LOW,0),set_(HIGH,0),ref('status'),'return 1')
    fn('cancel',already,refuse(s('@s',AGE,'1..'),'There is no active draft to discard.'),
       *eraser('@s'),msg('Draft discarded. The trails and Emberwell Court stay open.'),'return 1')
    results={'weir':'Split Weir recorded: the copper-indexed wall let keepers inspect where cistern overflow slowed before reaching the clay bed.',
             'rim':'High Rim recorded: the rock crest stood clear of the runoff, giving keepers a dry way to inspect the lower fan.'}
    for name,o in (('weir',LOW),('rim',HIGH)):
        fn(f'read/{name}',already,refuse(s('@s',AGE,'1..'),'Begin a draft at Emberwell Court first.'),
           f'execute if {s("@s",o,1)} run return run '+msg('That station is already in your draft. Read the other station or return to court.'),
           refuse(ft(name),'Stand centered at the signed coordinates and face the real target block. Use [Stations / status] for the bearing.'),
           set_(o,1),msg(results[name]),
           f'execute if {s("@s",LOW,1)} if {s("@s",HIGH,1)} run '+msg('Both readings are in. Return physically to the Emberwell arrival tile and submit.'),'return 1')
    fn('submit',already,refuse(s('@s',AGE,'1..'),'There is no live survey draft; begin one at Emberwell Court.'),
       refuse(s('@s',LOW,1),'Record Split Weir before submitting.'),refuse(s('@s',HIGH,1),'Record the High Rim before submitting.'),
       refuse(ft('court'),'Walk back and stand centered on the Emberwell arrival tile to submit.'),
       set_(DONE,1),*eraser('@s'),
       msg('Outwash Maintenance Survey filed: the old cistern sent overflow into a controlled clay fan; the dry high trail kept its inspection route open.'),'return 1')
    for name,(seat,floor,target,mat) in STATIONS.items():
        x,y,z=seat
        rules=[require('dimension minecraft:overworld'),require('entity '+selector('@s',loc(seat,.38),ground=True)),
               require(f'loaded {x} {y} {z}'),require(f'block {x} {y-1} {z} minecraft:{floor}'),
               *(require(f'block {x} {y+k} {z} minecraft:air') for k in range(3))]
        if target is None:
            fn(f'witness/{name}',*rules,'return 1');continue
        put(f'data/{NS}/predicate/{name}.json',{'condition':'minecraft:location_check',
           'predicate':{'position':{axis:{'min':q,'max':q+.999999} for axis,q in zip('xyz',target)}}})
        pos=' '.join(map(str,target))
        fn(f'witness/{name}',*rules,require(f'loaded {pos}'),require(f'block {pos} minecraft:{mat}'),
           set_(CTL,0,'#ray'),f'execute anchored eyes positioned ^ ^ ^0.20 anchored feet run return run '+ref(f'ray/{name}'))
        fn(f'ray/{name}',require('loaded ~ ~ ~'),
           f'execute if predicate {NS}:{name} if block ~ ~ ~ minecraft:{mat} run return 1',
           'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
           f'scoreboard players add #ray {CTL} 1',require(s('#ray',CTL,'..48')),
           'execute positioned ^ ^ ^0.20 run return run '+ref(f'ray/{name}'))
    return out

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('rehearsal','outwash','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    pack=compile_pack(a.rehearsal,a.outwash)
    with ZipFile(a.output,'x') as z:
        for path,data in sorted(pack.items()):zip_item(z,path,data)
