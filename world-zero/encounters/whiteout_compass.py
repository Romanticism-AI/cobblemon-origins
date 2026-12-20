"""Private OFF Whiteout Crown Compass, from exact signed pilgrimage geometry."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

NS='origins_whiteout_compass'
PADS={'drive':((-609,162,-2258),'Drive Wheel · intake +1, outlet +2'),
      'trim':((-609,162,-2248),'Trim Wheel · outlet -1'),
      'crown':((-605,162,-2253),'Crown Perch · test compass'),
      'north':((-605,162,-2259),'North intake bearing'),
      'east':((-601,162,-2253),'East outlet bearing')}
RETURN=(-675,156,-2326)
ROOM=(-628,159,-2278)
ALTAR=(-614,163,-2253)  # Proposal, not a control or a native egg.
HOST=('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92','32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5')
WING=('b787ca91ab11a6fddb438ea71f7307d6879ca7fa832988df5cd0a0fdd6e1a6c0','f6efcbb6b1f53da375c1259e1b094f356529a84c51b8805ccf5aabf2b5092817')
PROOF='53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c'
ACT={'drive':((1,'Advance drive wheel'),(5,'Reset compass to home')),
     'trim':((2,'Trim outlet one quarter back'),),'crown':((3,'Test compass'),)}
DIRECTIONS=('North','East','South','West')
HOME=(2,3)
TARGET=(0,1)
S='ocs_site=7,ocs_stage=3,ocs_level=10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=1,owpa_home=1,owpa_slot1=1,owzp_class=1..6,owzp_lv=10,owz_entry_safe=0,owca_death=0'
PAIR=(('ocs_nonce','ocs_seen'),('ocs_group','ocs_bg'),('ocs_size','ocs_bz'),('ocs_role','ocs_br'),
      ('ocs_site','ocs_bs'),('owz_realm','ocs_bw'),('ocs_deaths','ocs_dm'))


def need(ok,msg):
    if not ok:raise ValueError(msg)


def floor_ok(b):
    for (x,y,z),_ in PADS.values():
        need(b.get((x,y-1,z))=='polished_andesite' and all((x,y+i,z) not in b for i in range(3)),
             'Exact bearing or console floor changed')


def audit(host,wing,proof):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import read,floors,distances
    raw=proof.read_bytes();need(sha256(raw).hexdigest()==PROOF,'Exact Whiteout proof needed')
    p=json.loads(raw)
    need(tuple(p['rooms']['Crown Perch'])==PADS['crown'][0] and tuple(p['rooms']['Lens Gallery'])==ROOM
         and tuple(p['return'])==RETURN,'Signed room anchors changed')
    cc=PADS['crown'][0];north=PADS['north'][0];east=PADS['east'][0]
    need(north[:2]==cc[:2] and north[2]<cc[2] and east[1:]==cc[1:] and east[0]>cc[0]
         and all(p!=ALTAR for p,_ in PADS.values()),'Proposed puzzle does not match the crown bearings')
    report=[]
    for source,(pin,native) in ((host,HOST),(wing,WING)):
        need(sha256(source.read_bytes()).hexdigest()==pin,'Different Whiteout archive')
        with ZipFile(source) as z:r=z.read('region/r.-2.-5.mca')
        need(sha256(r).hexdigest()==native,'Wrong Whiteout region')
        b=read(r,(-2,-5))[1];floor_ok(b)
        try:floor_ok(b|{PADS['trim'][0]:'stone'})
        except ValueError:pass
        else:raise AssertionError('Obstructed trim allowed')
        f=floors(b);paths={}
        for key,(q,_) in PADS.items():
            d=distances(b,f,q);paths[key]=tuple(d[v] for v in [*(x for x,_ in PADS.values()),ROOM,RETURN])
        need(paths=={'drive':(0,10,9,5,13,45,140),'trim':(10,0,9,15,13,55,150),
                     'crown':(9,9,0,6,4,48,143),'north':(5,15,6,0,10,42,137),
                     'east':(13,13,4,10,0,52,147)},'Signed approach or return distances changed')
        report.append(paths)
    return {'original':report[0],'vigilWing':report[1],'live':False,'egg':False,'reward':False}


def build():
    out={}
    def f(k,*s):out[f'data/{NS}/function/{k}.mcfunction']='\n'.join(s)+'\n'
    def j(k,v):out[k]=json.dumps(v,separators=(',',':'))+'\n'
    def c(k):return f'function {NS}:{k}'
    def gate(v):return f'execute unless {v} run return 0'
    def say(s,color='aqua'):return 'tellraw @s '+json.dumps({'text':s,'color':color})
    def center(p,dy=0):return f'{p[0]+.5} {p[1]+dy} {p[2]+.5}'
    def at(k):return f'positioned {center(PADS[k][0])} if entity @s[distance=..0.86] if {c("geometry/"+k)}'
    def role(n):return f'execute if score @s ocs_size matches 2 unless score @s ocs_role matches {n} run return run '+say(
        f'Role {n} handles this wheel. Coordinate with your original survey partner.','yellow')
    def cue(k):
        comps=[{'text':'Crown Compass · ','color':'gray'}]
        for n,v in ACT[k]:comps.append({'text':f'[{v}] ','color':'gold','underlined':True,'clickEvent':{
                         'action':'run_command','value':f'/trigger owq_input set {n}'}})
        return 'tellraw @s '+json.dumps(comps)
    g=['score #armed '+k+' matches 1' for k in ('owca_gate','owpa_gate','owq_ctl')]+[
      'score #'+k+' ocs_ctl matches 1' for k in ('armed','geometry','room_whiteout')]
    fields='intake outlet nonce stamp peer done here hint input'.split()
    j('pack.mcmeta',{'pack':{'pack_format':48,'description':'Whiteout Crown Compass (OFF)'}})
    for k in ('load','tick'):j(f'data/minecraft/tags/function/{k}.json',{'values':[f'{NS}:{k}']})
    f('load','scoreboard objectives add owq_ctl dummy','scoreboard players set #four owq_ctl 4',
      'scoreboard objectives add owq_input trigger','scoreboard objectives add owq_leave minecraft.custom:minecraft.leave_game',
      *(f'scoreboard objectives add owq_{k} dummy' for k in fields if k!='input'),c('operator/disarm'))
    f('clean','execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=owq.review]')
    f('operator/disarm','scoreboard players set #armed owq_ctl 0',*(f'scoreboard players reset * owq_{k}' for k in fields),c('clean'))
    f('operator/arm',*(gate(t) for t in g if 'owq_ctl' not in t),gate('score #four owq_ctl matches 4'),
      'scoreboard players set #armed owq_ctl 1','return 1')
    f('tick','execute unless '+g[2]+' run return run '+c('clean'),
      *(f'execute unless {t} run return run '+c('operator/disarm') for t in g if t!=g[2]),
      'execute as @a[scores={owq_input=1..}] at @s run '+c('request'),'scoreboard players reset @a owq_input',
      'execute as @a[scores={owq_hint=1..}] run scoreboard players set @s owq_here 0',
      f'execute as @a[gamemode=adventure,scores={{{S}}}] at @s run '+c('offer'),
      'execute as @a[scores={owq_hint=1..,owq_here=0}] run scoreboard players reset @s owq_hint',
      *(f'execute in minecraft:overworld run {c("display/"+k)}' for k in PADS))
    f('seat',*(gate(t) for t in g),gate('score #four owq_ctl matches 4'),gate('dimension minecraft:overworld'),
      gate(f'entity @s[gamemode=adventure,nbt={{DeathTime:0s,OnGround:1b}},scores={{{S}}}]'),
      'execute if entity @s[nbt={Health:0.0f}] run return 0',
      *(gate(f'score @s {a} = @s {b}') for a,b in PAIR),gate('score #now ocs_clock matches 0..'),
      gate('score @s ocs_exp > #now ocs_clock'),gate('score @s ocs_role <= @s ocs_size'),
      'function origins_starter:authority/read',gate('score #alive ocs_ctl matches 1'),'return 1')
    f('sync','scoreboard players add @s owq_leave 0',
      'execute unless score @s owq_stamp = @s owq_leave run return run '+c('fresh'),
      'execute unless score @s owq_nonce = @s ocs_nonce run return run '+c('fresh'))
    f('fresh','scoreboard players operation @s owq_stamp = @s owq_leave',
      'scoreboard players operation @s owq_nonce = @s ocs_nonce',
      *(f'scoreboard players reset @s owq_{k}' for k in ('done','hint','peer')),c('home'),'return 1')
    f('home','scoreboard players set @s owq_intake '+str(HOME[0]),'scoreboard players set @s owq_outlet '+str(HOME[1]),
      'scoreboard players reset @s owq_peer')
    f('offer',gate(c('seat')),c('sync'),'execute if score @s owq_done = @s ocs_nonce run return 0',
      *(f'execute {at(k)} run return run '+c('offer/'+k) for k in ACT))
    f('request',gate(c('seat')),c('sync'),'execute if score @s owq_done = @s ocs_nonce run return 0',
      *(f'execute if score @s owq_input matches {n} {at(k)} run return run '+c('press/'+str(n))
        for k,buttons in ACT.items() for n,_ in buttons))
    for i,(k,(p,label)) in enumerate(PADS.items(),1):
        x,y,z=p
        f('geometry/'+k,gate(f'loaded {x} {y} {z}'),gate(f'block {x} {y-1} {z} minecraft:polished_andesite'),
          *(gate(f'block {x} {y+b} {z} minecraft:air') for b in range(3)),'return 1')
        if k in ACT:
            f('offer/'+k,f'scoreboard players set @s owq_here {i}',
              f'execute unless score @s owq_hint matches {i} run '+cue(k),
              f'scoreboard players set @s owq_hint {i}','scoreboard players enable @s owq_input')
        display=f'@e[type=minecraft:text_display,tag=owq.review,tag=owq.{k}]'
        label_s=json.dumps({'text':label,'color':'aqua' if k in ('north','east') else 'gold'},
                           ensure_ascii=False,separators=(',',':'))
        f('display/'+k,gate(f'loaded {x} {y} {z}'),f'execute unless {c("geometry/"+k)} run return run kill {display}',
          f'execute positioned {center(p)} unless entity @a[distance=..20] run return run kill {display}',
          f"""execute positioned {center(p,2.35)} unless entity {display[:-1]},distance=..0.08] run summon minecraft:text_display ~ ~ ~ {{Tags:["owq.review","owq.{k}"],billboard:"center",text:'{label_s}'}}""")
    for k in ('intake','outlet'):
        f('read/'+k,*(f'execute if score @s owq_{k} matches {i} run '+say(k.title()+f' points {d}.')
                         for i,d in enumerate(DIRECTIONS)),
          *(f'execute if score @s owq_{k} matches {i} if entity @a[tag=owq_reader,limit=1] run '+
            say(k.title()+f' points {d}.').replace('tellraw @s','tellraw @a[tag=owq_reader,limit=1]')
            for i,d in enumerate(DIRECTIONS)))
    f('read',c('read/intake'),c('read/outlet'))
    f('press/1',role(1),'tag @a[tag=owq_reader] remove owq_reader',
      'scoreboard players add @s owq_intake 1','scoreboard players add @s owq_outlet 2',
      'scoreboard players operation @s owq_intake %= #four owq_ctl',
      'scoreboard players operation @s owq_outlet %= #four owq_ctl',c('read'))
    f('press/5',role(1),c('home'),say('Compass returned home. The Perch needs intake North and outlet East.'))
    f('press/2',role(2),'tag @a[tag=owq_reader] remove owq_reader','tag @a[tag=owq_owner] remove owq_owner',
      'execute if score @s ocs_size matches 1 run return run '+c('trim'),c('coordinate'))
    f('trim','scoreboard players add @s owq_outlet 3','scoreboard players operation @s owq_outlet %= #four owq_ctl',c('read'))
    f('coordinate','tag @s add owq_reader','scoreboard players set #count owq_ctl 0',
      f'execute positioned {center(PADS["crown"][0])} as @a[distance=..11,scores={{ocs_size=2,ocs_role=1,ocs_stage=3}}] at @s '
      f'if function {NS}:seat if score @s owq_stamp = @s owq_leave if score @s owq_nonce = @s ocs_nonce '
      f'if score @s ocs_nonce = @a[tag=owq_reader,limit=1] ocs_nonce if score @s ocs_group = @a[tag=owq_reader,limit=1] ocs_group run {c("mark")}',
      f'execute if score #count owq_ctl matches 1 as @a[tag=owq_owner,limit=1] run {c("trim")}',
      'execute if score #count owq_ctl matches 1 as @a[tag=owq_owner,limit=1] run scoreboard players operation @s owq_peer = @a[tag=owq_reader,limit=1] owq_leave',
      'execute unless score #count owq_ctl matches 1 run '+say('Your original drive-wheel partner must be on the Perch ledge.','yellow'),
      'tag @a[tag=owq_reader] remove owq_reader','tag @a[tag=owq_owner] remove owq_owner')
    f('mark','tag @s add owq_owner','scoreboard players add #count owq_ctl 1')
    f('press/3',role(1),gate(c('geometry/north')),gate(c('geometry/east')),
      'tag @a[tag=owq_reader] remove owq_reader','tag @a[tag=owq_owner] remove owq_owner','tag @a[tag=owq_tester] remove owq_tester',
      c('read'),
      f'execute unless score @s owq_intake matches {TARGET[0]} run return run '+say('Intake must point North. The drive wheel changes both bearings.','yellow'),
      f'execute unless score @s owq_outlet matches {TARGET[1]} run return run '+say('Outlet must point East. Trim it without moving the intake.','yellow'),
      'execute if score @s ocs_size matches 1 run return run '+c('finish'),c('test_pair'))
    f('test_pair','tag @s add owq_tester','scoreboard players set #count owq_ctl 0',
      f'execute positioned {center(PADS["crown"][0])} as @a[distance=..1.2,scores={{ocs_size=2,ocs_role=2,ocs_stage=3}}] at @s '
      f'if function {NS}:seat if score @s owq_stamp = @s owq_leave if score @s owq_nonce = @s ocs_nonce '
      'if score @s owq_leave = @a[tag=owq_tester,limit=1] owq_peer '
      f'if score @s ocs_nonce = @a[tag=owq_tester,limit=1] ocs_nonce if score @s ocs_group = @a[tag=owq_tester,limit=1] ocs_group run {c("mark")}',
      f'execute if score #count owq_ctl matches 1 as @a[tag=owq_owner,limit=1] run {c("finish")}',
      'execute if score #count owq_ctl matches 1 run '+c('finish'),
      'execute unless score #count owq_ctl matches 1 run '+say('Your original trim operator must have turned the outlet and now stand at Crown Perch.','yellow'),
      'tag @a[tag=owq_tester] remove owq_tester','tag @a[tag=owq_owner] remove owq_owner')
    f('finish','scoreboard players operation @s owq_done = @s ocs_nonce',
      say('Compass aligned. Confirm the usual Perch survey. No ritual, guardian, or dungeon clear.'))
    return out


def export(path):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(build().items()):
            i=ZipInfo(k,date_time=(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,v)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('host','wing','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();print(json.dumps(audit(a.host,a.wing,a.proof),indent=2));export(a.output)
