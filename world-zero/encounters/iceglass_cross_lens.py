"""Optional exact Iceglass Relay L6 split-lens puzzle; no boss, grant or blocks."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

NS='origins_iceglass_cross_lens'
SIG={
    'west':(-1456,123,-1890),
    'east':(-1444,123,-1890),
}
TEST=(-1450,123,-1885)
RETREAT=(-1445,122,-1919)
WINDOW=180
HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
REVIEW='46d60a359c0840353d57c26e8b5d86042eb59ae247931b3a470a80351f3b8200'
REGION='region/r.-3.-4.mca'
REVIEW_REGION='53ea8c4937c30fd32aa0035e9c664e9bd81daa7679575d2000518a98227be37c'
PROOF='0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687'
MAIN='origins_starter'
GATES='owca_gate owpa_gate oir_ctl'.split()
FOOT='gamemode=adventure,nbt={OnGround:1b,DeathTime:0s}'
SCORES='ocs_site=4,ocs_stage=2,ocs_level=6..10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=1,owpa_home=1,owpa_slot1=1,owzp_class=1..6,owzp_lv=6..10,owz_entry_safe=0,owca_death=0'
BOUND=('ocs_nonce ocs_seen','ocs_group ocs_bg','ocs_size ocs_bz','ocs_role ocs_br',
       'ocs_site ocs_bs','owz_realm ocs_bw','ocs_deaths ocs_dm')


def require(ok,because):
    if not ok:raise ValueError(because)


def material_ok(blocks):
    for p in SIG.values():
        x,y,z=p
        require(blocks.get((x,y-1,z))=='polished_tuff' and blocks.get((x,y+3,z))=='sea_lantern'
                and all((x,y+i,z) not in blocks for i in range(3)),'Exact dry lamp stencil missing')


def audit(host,review,proof):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import read,floors,distances
    holds=[]
    data=proof.read_bytes()
    require(sha256(data).hexdigest()==PROOF,'Canonical Iceglass proof needed')
    e=json.loads(data)
    require([list(SIG['west']),list(SIG['east'])]==[e['role_stances']['West Lens'],e['role_stances']['East Lens']]
            and e['chambers']['Split Lens Gallery']['feet']==list(TEST)
            and e['return_socket']==list(RETREAT),'Signed Iceglass placement mismatch')
    for path,pin in ((host,HOST),(review,REVIEW)):
        require(sha256(path.read_bytes()).hexdigest()==pin,'Exact archived host/review ZIP needed')
        with ZipFile(path) as z:raw=z.read(REGION)
        if path==review:require(sha256(raw).hexdigest()==REVIEW_REGION,'Unexpected art region')
        blocks=read(raw,(-3,-4))[1]
        material_ok(blocks)
        paths={}
        f=floors(blocks)
        for k,p in SIG.items():
            d=distances(blocks,f,p)
            paths[k]=[d[SIG['east' if k=='west' else 'west']],d[TEST],d[RETREAT]]
        require(paths=={'west':[22,11,40],'east':[22,11,40]},'Lens and dry return routes changed')
        holds.append(paths)
        try:material_ok(blocks|{SIG['east']:'stone'})
        except ValueError:pass
        else:raise AssertionError('Occupied lens must fail')
    return {'geometry':holds[0],'reviewGeometry':holds[1],'soloWindowTicks':WINDOW,
            'nativeAuthority':False,'nativeVictory':False,'liveInstalled':False,'reward':False}


def build():
    b={}
    def fn(n,*lines):b[f'data/{NS}/function/{n}.mcfunction']='\n'.join(lines)+'\n'
    def js(n,d):b[n]=json.dumps(d,separators=(',',':'))+'\n'
    def call(n):return f'function {NS}:{n}'
    def test(cond):return f'execute unless {cond} run return 0'
    def say(msg,color='aqua'):return 'tellraw @s '+json.dumps({'text':msg,'color':color})
    def at(p):return f'{p[0]+.5} {p[1]} {p[2]+.5}'
    def cue(msg,action):
        return 'tellraw @s '+json.dumps([{'text':'Iceglass Relay · ','color':'aqua'},
            {'text':msg,'color':'gold','underlined':True,'clickEvent':{'action':'run_command','value':f'/trigger oir_press set {action}'}}])
    def pos(name):return f'positioned {at(SIG[name])} if entity @s[distance=..0.9]'
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Iceglass Relay: Cross-Lens Transfer (OFF)'}})
    for key in ('load','tick'):
        js(f'data/minecraft/tags/function/{key}.json',{'values':[f'{NS}:{key}']})
    owned=('pulse','began','done','here','hint')
    fn('load','scoreboard objectives add oir_ctl dummy','scoreboard objectives add oir_press trigger',
       *(f'scoreboard objectives add oir_{x} dummy' for x in owned),call('operator/disarm'))
    gates=[test(f'score #armed {k} matches 1') for k in GATES]
    gates+= [test(f'score {k} ocs_ctl matches 1') for k in ('#armed','#geometry','#room_iceglass')]
    fn('operator/arm',*(x for x in gates if 'oir_ctl' not in x),
       'scoreboard players set #armed oir_ctl 1','return 1')
    fn('operator/disarm','scoreboard players set #armed oir_ctl 0',
       *(f'scoreboard players reset * oir_{x}' for x in (*owned,'press')),'return 1')
    fn('tick',gates[2],*(f'execute unless {g.removeprefix("execute unless ").removesuffix(" run return 0")} run return run '+call('operator/disarm')
                     for g in gates if g!=gates[2]),
       'execute as @a[scores={oir_press=1..}] at @s run '+call('request'),
       'scoreboard players reset @a oir_press',
       'execute as @a[scores={oir_hint=1..2}] run scoreboard players set @s oir_here 0',
       f'execute as @a[{FOOT},scores={{{SCORES}}}] at @s run '+call('offer'),
       'execute as @a[scores={oir_hint=1..2,oir_here=0}] run scoreboard players reset @s oir_hint')
    fn('seat',
       *gates,'execute unless dimension minecraft:overworld run return 0',
       test(f'entity @s[{FOOT},scores={{{SCORES}}}]'),
       'execute if entity @s[nbt={Health:0.0f}] run return 0',
       *(test(f'score @s {a} = @s {c}') for a,c in (line.split() for line in BOUND)),
       test('score #now ocs_clock matches 0..'),test('score @s ocs_exp > #now ocs_clock'),
       test('score @s owzp_lv >= @s ocs_level'),test('score @s ocs_role <= @s ocs_size'),
       f'function {MAIN}:authority/read',test('score #alive ocs_ctl matches 1'),'return 1')
    fn('offer',test(call('seat')),
       *(f'execute {pos(k)} if {call("geometry/"+k)} run return run '+call('offer/'+k) for k in SIG))
    fn('request',test(call('seat')),
       'execute if score @s oir_done = @s ocs_nonce run return 0',
       *(f'execute if score @s oir_press matches {i} {pos(k)} if {call("geometry/"+k)} run return run '+call('press/'+k)
          for i,k in enumerate(SIG,1)))
    for i,(name,(x,y,z)) in enumerate(SIG.items(),1):
        fn('geometry/'+name,test(f'loaded {x} {y} {z}'),
           test(f'block {x} {y-1} {z} minecraft:polished_tuff'),
           *(test(f'block {x} {y+j} {z} minecraft:air') for j in range(3)),
           test(f'block {x} {y+3} {z} minecraft:sea_lantern'),'return 1')
        if name=='west':
            hint=[f'execute if score @s ocs_size matches 2 unless score @s oir_hint matches {i} run '+
                  say('West Lens: stay grounded under this lamp. Your partner starts transfer from the East Lens.'),
                  f'execute if score @s ocs_size matches 1 unless score @s oir_hint matches {i} run '+
                  cue('[Charge West Lens • then cross to East Lens]',i),
                  'execute if score @s ocs_size matches 1 run scoreboard players enable @s oir_press']
        else:
            hint=[f'execute unless score @s oir_hint matches {i} run '+cue('[Fire East Lens]',i),
                   'scoreboard players enable @s oir_press']
        fn('offer/'+name,
           'execute if score @s oir_done = @s ocs_nonce run return 0',
           f'scoreboard players set @s oir_here {i}',*hint,f'scoreboard players set @s oir_hint {i}')
    fn('press/west',test('score @s ocs_size matches 1'),
       'scoreboard players operation @s oir_pulse = @s ocs_nonce',
       'scoreboard players operation @s oir_began = #now ocs_clock',
       say('West Lens charged for 9 seconds. Follow the gallery to the East Lens.'))
    fn('press/east',
       'execute if score @s ocs_size matches 2 if score @s ocs_role matches 2 run return run '+call('paired'),
       'execute if score @s ocs_size matches 2 run return run '+say('Role 2 fires the East Lens. Hold the West Lens instead.','yellow'),
       'execute unless score @s oir_pulse = @s ocs_nonce run return run '+say('Charge the West Lens first.','yellow'),
       test('score @s oir_began matches 0..'),
       'scoreboard players operation #elapsed oir_ctl = #now ocs_clock',
       'scoreboard players operation #elapsed oir_ctl -= @s oir_began',
       f'execute unless score #elapsed oir_ctl matches 0..{WINDOW-1} run return run '+call('vent'),
       call('settled'))
    fn('vent','scoreboard players reset @s oir_pulse','scoreboard players reset @s oir_began',
       say('The pulse vented. Recharge the West Lens and cross within 9 seconds. The return stays open.','yellow'))
    fn('paired','tag @a[tag=oir_actor] remove oir_actor','tag @a[tag=oir_west] remove oir_west',
       'tag @s add oir_actor','scoreboard players set #count oir_ctl 0',
       f'execute positioned {at(SIG["west"])} as @a[distance=..0.9,{FOOT},scores={{ocs_size=2,ocs_role=1}}] at @s '
       f'if function {NS}:geometry/west if score @s ocs_nonce = @a[tag=oir_actor,limit=1] ocs_nonce '
       f'if score @s ocs_group = @a[tag=oir_actor,limit=1] ocs_group if function {NS}:seat run '+call('mark'),
       'execute if score #count oir_ctl matches 1 run '+call('finish_pair'),
       'execute unless score #count oir_ctl matches 1 run '+
       say('Your original partner must hold the West Lens under its lamp while you fire. Try again.','yellow'),
       'tag @a[tag=oir_actor] remove oir_actor','tag @a[tag=oir_west] remove oir_west')
    fn('mark','tag @s add oir_west','scoreboard players add #count oir_ctl 1')
    fn('finish_pair','execute as @a[tag=oir_west,limit=1] run '+call('settled'),call('settled'))
    fn('settled','scoreboard players operation @s oir_done = @s ocs_nonce',
       'scoreboard players reset @s oir_pulse','scoreboard players reset @s oir_began',
       say('Both lenses aligned. Regroup in the Split Lens Gallery and confirm the survey control. No dungeon clear.'))
    return b


def export(path):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name,content in sorted(build().items()):
            info=ZipInfo(name,date_time=(2024,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            z.writestr(info,content)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('host','review','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.host,a.review,a.proof),indent=2))
    export(a.output)
