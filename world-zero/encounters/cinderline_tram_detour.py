"""Separate OFF Split Tram puzzle, built against exact native Cinderline terrain."""
from argparse import ArgumentParser
from hashlib import sha256
from math import dist,floor
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

NS='origins_cinderline_tram'
PADS=dict(read=(-1732,94,1250),near=(-1732,94,1252),far=(-1727,94,1252),
          finish=(-1723,94,1251),wrong=(-1723,94,1243))
BLOCK=(-1731,95,1250)
TEST=(-1727,94,1247)
EXITS=((-1784,96,1249),(-1788,99,1269))
REGION='region/r.-4.2.mca'
ARCHIVES={
 'host':('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92',
         'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db'),
 'review':('1e235cd20df7becc0c610cc24b4904e449ce7e5f784317b37177b12efce440a6',
           '6046a0d849605e49bac89797b9c9ce9c2d447be618778b950e79041bdfb2e644'),
}
PROOF='466db0dc52ab3bdd6c97005944033a2e9f5d94990d62ea301abc12fb3130b792'
GATES='owca_gate owpa_gate otr_ctl'.split()
FOOT='gamemode=adventure,nbt={OnGround:1b,DeathTime:0s}'
SCORES='ocs_site=3,ocs_stage=2,ocs_level=3..10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=3,owpa_home=3,owpa_slot1=1,owzp_class=1..6,owzp_lv=3..10,owz_entry_safe=0,owca_death=0'
BOUND=('ocs_nonce ocs_seen','ocs_group ocs_bg','ocs_size ocs_bz','ocs_role ocs_br',
       'ocs_site ocs_bs','owz_realm ocs_bw','ocs_deaths ocs_dm')
LABELS=('Read basalt obstruction','Walk onto the south maintenance shoulder',
        'Trace beyond the tram median','Signal clear at the south gantry lamp','Try the north spur')


def require(ok,why):
    if not ok:raise ValueError(why)


def first_hit(b,feet,target):
    start=(feet[0]+.5,feet[1]+1.62,feet[2]+.5);end=tuple(n+.5 for n in target)
    size=dist(start,end)
    step=tuple((e-s)*.2/size for s,e in zip(start,end))
    return next((p for i in range(1,17)
                 if (p:=tuple(floor(s+i*d) for s,d in zip(start,step))) in b),None)


def audit(host,review,proof):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import read,floors,distances
    data=proof.read_bytes()
    require(sha256(data).hexdigest()==PROOF,'Exact canonical Cinderline proof required')
    e=json.loads(data)
    require(tuple(e['anchors']['test'])==TEST and tuple(map(tuple,(e['entry'],e['independent_return_mouth'])))==EXITS,
            'Original Split Tram/exit anchors differ')
    paths={}
    for scope,file in [('host',host),('review',review)]:
        pin,region=ARCHIVES[scope]
        require(sha256(file.read_bytes()).hexdigest()==pin,'Different Cinderline archive')
        with ZipFile(file) as z:raw=z.read(REGION)
        require(sha256(raw).hexdigest()==region,'Other Cinderline region')
        b=read(raw,(-4,2))[1]
        require(b.get(BLOCK)=='basalt' and b.get((BLOCK[0],94,BLOCK[2]))=='basalt'
                and first_hit(b,PADS['read'],BLOCK)==BLOCK,'No first-hit basalt face on actual tram median')
        require(first_hit(b|{PADS['read'][:1]+(95,1250):'stone'},PADS['read'],BLOCK)!=BLOCK,'Artificial occlusion accepted')
        for key,(x,y,z) in PADS.items():
            require(b.get((x,y-1,z))=='polished_tuff' and all((x,y+i,z) not in b for i in range(3)),'Dry tram pad mismatch')
            if key in ('finish','wrong'):
                require(b.get((x,99,z))=='sea_lantern' and (*((x,99,z)),'sea_lantern')
                        in map(tuple,e['fixtures']['tram_gantry']),'Not a signed gantry lamp')
        f=floors(b)
        p=tuple(PADS[k] for k in ('read','near','far','finish'))
        d=[distances(b,f,k) for k in p]
        paths[scope]=[d[i][p[i+1]] for i in range(3)]
        require(paths[scope]==[2,5,5] and all(d[i+1][p[i]]==paths[scope][i] for i in range(3)),'Detour connectivity drift')
        require(d[-1][TEST]==8 and all(x in d[-1] for x in EXITS),'Prior test or dry escape cut off')
    return {'branches':paths,'sourceFirstHit':BLOCK,'live':False,'reward':False,'boss':False}


def build():
    files={}
    def fn(n,*lines):files[f'data/{NS}/function/{n}.mcfunction']='\n'.join(lines)+'\n'
    def js(n,d):files[n]=json.dumps(d,separators=(',',':'))+'\n'
    def call(n):return f'function {NS}:{n}'
    def test(c):return f'execute unless {c} run return 0'
    def say(m,c='aqua'):return 'tellraw @s '+json.dumps({'text':m,'color':c})
    def xyz(p):return ' '.join(map(str,p))
    def center(p):return xyz((p[0]+.5,p[1],p[2]+.5))
    def cue(i):return 'tellraw @s '+json.dumps([{'text':'Split Tram · ','color':'gray'},
      {'text':'['+LABELS[i-1]+']','color':'gold','underlined':True,
       'clickEvent':{'action':'run_command','value':f'/trigger otr_input set {i}'}}])
    def loc(key):return f' positioned {center(PADS[key])} if entity @s[distance=..0.83] if {call("geometry/"+key)}'
    gates=['score #armed '+g+' matches 1' for g in GATES]+[f'score #{k} ocs_ctl matches 1' for k in ('armed','geometry','room_cinderline')]
    state='nonce read path done hint here stamp input'.split()
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Cinderline Split Tram: Median Detour (OFF)'}})
    for k in ('load','tick'):
        js(f'data/minecraft/tags/function/{k}.json',{'values':[f'{NS}:{k}']})
    fn('load','scoreboard objectives add otr_ctl dummy','scoreboard objectives add otr_input trigger',
       'scoreboard objectives add otr_leave minecraft.custom:minecraft.leave_game',
       *(f'scoreboard objectives add otr_{k} dummy' for k in state if k!='input'),call('operator/disarm'))
    fn('operator/disarm','scoreboard players set #armed otr_ctl 0',*(f'scoreboard players reset * otr_{k}' for k in state))
    fn('operator/arm',*(test(g) for g in gates if 'otr_ctl' not in g),'scoreboard players set #armed otr_ctl 1','return 1')
    fn('tick',test(gates[2]),
       *(f'execute unless {g} run return run '+call('operator/disarm') for g in gates if g!=gates[2]),
       'execute as @a[scores={otr_input=1..}] at @s run '+call('request'),'scoreboard players reset @a otr_input',
       'execute as @a[scores={otr_hint=1..}] run scoreboard players set @s otr_here 0',
       f'execute as @a[{FOOT},scores={{{SCORES}}}] at @s run '+call('offer'),
       'execute as @a[scores={otr_hint=1..,otr_here=0}] run scoreboard players reset @s otr_hint')
    fn('seat',*(test(g) for g in gates),test('dimension minecraft:overworld'),
       test(f'entity @s[{FOOT},scores={{{SCORES}}}]'),'execute if entity @s[nbt={Health:0.0f}] run return 0',
       *(test(f'score @s {a} = @s {b}') for a,b in (k.split() for k in BOUND)),
       test('score #now ocs_clock matches 0..'),test('score @s ocs_exp > #now ocs_clock'),
       test('score @s owzp_lv >= @s ocs_level'),test('score @s ocs_role <= @s ocs_size'),
       'function origins_starter:authority/read',test('score #alive ocs_ctl matches 1'),'return 1')
    fn('rebind','scoreboard players add @s otr_leave 0',
       'execute unless score @s otr_stamp = @s otr_leave run return run '+call('fresh'),
       'execute unless score @s otr_nonce = @s ocs_nonce run return run '+call('fresh'))
    fn('fresh','scoreboard players operation @s otr_nonce = @s ocs_nonce',
       'scoreboard players operation @s otr_stamp = @s otr_leave',
       *(f'scoreboard players reset @s otr_{k}' for k in ('read','path','done','hint')),'return 1')
    fn('offer',test(call('seat')),call('rebind'),'execute if score @s otr_done = @s ocs_nonce run return 0',
       *(f'execute{loc(k)} run return run '+call('offer/'+k) for k in PADS))
    fn('request',test(call('seat')),call('rebind'),'execute if score @s otr_done = @s ocs_nonce run return 0',
       *(f'execute if score @s otr_input matches {i}{loc(k)} run return run '+call('press/'+k) for i,k in enumerate(PADS,1)))
    for i,(k,(x,y,z)) in enumerate(PADS.items(),1):
        extra=[test(f'block {xyz(BLOCK)} minecraft:basalt')] if k=='read' else (
            [test(f'block {x} 99 {z} minecraft:sea_lantern')] if k in ('finish','wrong') else [])
        fn('geometry/'+k,test(f'loaded {x} {y} {z}'),test(f'block {x} {y-1} {z} minecraft:polished_tuff'),
           *(test(f'block {x} {y+h} {z} minecraft:air') for h in range(3)),*extra,'return 1')
        role=1 if k=='read' else 2
        fn('offer/'+k,f'execute if score @s ocs_size matches 2 unless score @s ocs_role matches {role} run return 0',
           f'scoreboard players set @s otr_here {i}',f'execute unless score @s otr_hint matches {i} run '+cue(i),
           f'scoreboard players set @s otr_hint {i}','scoreboard players enable @s otr_input')
    # Read the obstruction from the actor's actual eyes; aiming through other
    # solids cannot count, even if the pad and target block remain intact.
    js(f'data/{NS}/predicate/median.json',{'condition':'minecraft:location_check','predicate':{'position':
       {ax:{'min':k,'max':k+.999999} for ax,k in zip('xyz',BLOCK)}}})
    fn('press/read','execute if score @s ocs_size matches 2 unless score @s ocs_role matches 1 run return 0',
       'scoreboard players set #ray otr_ctl 0',
       f'execute store result score #hit otr_ctl anchored eyes positioned ^ ^ ^0.20 anchored feet run {call("ray")}',
       'execute unless score #hit otr_ctl matches 1 run return run '+say('Look at the basalt median just east of your boots.','yellow'),
       'scoreboard players operation @s otr_read = @s ocs_nonce',
       say('Tram median logged. Use the south maintenance shoulder, stay beyond the end of the basalt, then signal at the south gantry lamp.'))
    fn('ray',test('loaded ~ ~ ~'),f'execute if predicate {NS}:median if block ~ ~ ~ minecraft:basalt run return 1',
       'execute unless block ~ ~ ~ minecraft:air run return 0','scoreboard players add #ray otr_ctl 1',
       test('score #ray otr_ctl matches ..15'),f'execute positioned ^ ^ ^0.20 run {call("ray")}')
    pilot='execute if score @s ocs_size matches 2 unless score @s ocs_role matches 2 run return 0'
    solo_clear='execute if score @s ocs_size matches 1 unless score @s otr_read = @s ocs_nonce run return run '+say('Inspect the basalt median first.','yellow')
    fn('press/near',pilot,solo_clear,'scoreboard players set @s otr_path 1',
       say('South shoulder marked. Continue past the far end of the basalt median.'))
    fn('press/far',pilot,solo_clear,
       'execute unless score @s otr_path matches 1 run return run '+say('Start at the near shoulder to certify the detour.','yellow'),
       'scoreboard players set @s otr_path 2',say('Far side marked. Signal beneath the south gantry lamp.'))
    fn('press/wrong',pilot,'scoreboard players reset @s otr_path',
       say('North is the ordinary tram line, not the maintenance detour. Check the two south shoulders again. Both exits stay open.','yellow'))
    fn('press/finish',pilot,solo_clear,
       'execute unless score @s otr_path matches 2 run return run '+say('Both south shoulders must be checked in order.','yellow'),
       'execute if score @s ocs_size matches 2 run return run '+call('paired'),call('settled'))
    fn('paired','tag @a[tag=otr_runner] remove otr_runner','tag @a[tag=otr_inspector] remove otr_inspector',
       'tag @s add otr_runner','scoreboard players set #count otr_ctl 0',
       f'execute positioned {center(TEST)} as @a[distance=..1.1,{FOOT},scores={{ocs_size=2,ocs_role=1}}] at @s '
       f'if function {NS}:seat if score @s otr_stamp = @s otr_leave if score @s otr_read = @s ocs_nonce '
       f'if score @s ocs_nonce = @a[tag=otr_runner,limit=1] ocs_nonce '
       f'if score @s ocs_group = @a[tag=otr_runner,limit=1] ocs_group run {call("mark")}',
       'execute if score #count otr_ctl matches 1 run '+call('finish_pair'),
       'execute unless score #count otr_ctl matches 1 run '+say('The original inspector must read the basalt face and reach the tram survey marker. Your shoulder checks are saved.','yellow'),
       'tag @a[tag=otr_runner] remove otr_runner','tag @a[tag=otr_inspector] remove otr_inspector')
    fn('mark','tag @s add otr_inspector','scoreboard players add #count otr_ctl 1')
    fn('finish_pair','execute as @a[tag=otr_inspector,limit=1] run '+call('settled'),call('settled'))
    fn('settled','scoreboard players operation @s otr_done = @s ocs_nonce',
       'scoreboard players reset @s otr_path',say('Maintenance bypass checked. Meet at the tram survey marker. No dungeon clear.'))
    return files


def export(path):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for key,v in sorted(build().items()):
            i=ZipInfo(key,date_time=(2024,1,1,0,0,0))
            i.compress_type=ZIP_DEFLATED
            z.writestr(i,v)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('host','review','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.host,a.review,a.proof),indent=2))
    export(a.output)
