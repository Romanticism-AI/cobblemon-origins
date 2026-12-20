"""Moraine Intake's optional, simulated meltwater-batch inspection. OFF."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

NS='origins_moraine_clarifier'
ST={
  'screen':((-1794,84,-1091),'andesite',(-1794,85,-1092),'copper_block'),
  'basin':((-1783,82,-1076),'polished_tuff',(-1782,85,-1076),'copper_block'),
  'runner':((-1770,81,-1057),'andesite',(-1770,82,-1058),'cyan_terracotta'),
}
RET=(-1785,81,-1110)
HOST=('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92',
      'beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d')
WHEEL=('c48dd19e5a3d596ce9b22bd80216deecc98ea71dbd06ac8e1eae10a3d3373e1c',
       'fd8e057b7fd263388bf6aaa2219399c16a00963518d0616178e14cd7e916e0e3')
PIN='4fbfebe8fa75cf8df6319f8632ade6673d6f60bc6e4956090d04b5c26876029a'
ACT={1:('screen','Draw fresh batch','fill'),2:('screen','Use coarse rack','coarse'),
     3:('screen','Use fine cloth (can lose a clear measure)','fine'),
     4:('basin','Skim the settled surface','skim'),
     5:('basin','Open low drain (can lose a clear measure)','drain'),
     6:('runner','Test Runner feed','judge')}
# (grit, suspended silt, clear measures, clogged cloth)
STATES=tuple(product((0,1),(0,1),(0,1,2),(0,1)))
INITIAL=(1,1,2,0)
CLEAR=(0,0,2,0)
FOOT='gamemode=adventure,nbt={OnGround:1b,DeathTime:0s}'
REQ='ocs_site=1,ocs_stage=1..3,ocs_level=3..10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=1,owpa_home=1,owpa_slot1=1,owzp_class=1..6,owzp_lv=3..10,owz_entry_safe=0,owca_death=0'
CHECKS=(('ocs_nonce','ocs_seen'),('ocs_group','ocs_bg'),('ocs_size','ocs_bz'),('ocs_role','ocs_br'),
        ('ocs_site','ocs_bs'),('owz_realm','ocs_bw'),('ocs_deaths','ocs_dm'))


def transition(action,state):
    g,s,w,c=state
    if c:return state,'Fine cloth clogged. Draw a fresh batch at the copper screen.'
    if action=='coarse':return (0,s,w,0),'Coarse rack catches grit without losing clear water.'
    if action=='fine':
        if g:return (g,s,w,1),'Grit choked the fine cloth. Draw a fresh batch and start with the coarse rack.'
        if not s:return state,'Already free of suspended silt. No clear water lost.'
        return (0,0,max(0,w-1),0),'Fine cloth caught silt but lost one clear measure.'
    if action=='skim':
        if g:return state,'Loose grit still rolls through the basin. Return to the coarse rack.'
        return (0,0,w,0),'Surface skim leaves silt behind without losing clear volume.'
    if action=='drain':return (g,1,max(0,w-1),0),'Low drain stirred up sediment and lost one clear measure.'
    raise ValueError(action)


def check(ok,msg):
    if not ok:raise ValueError(msg)


def geometry_ok(b):
    for (x,y,z),m,fixture,piece in ST.values():
        check(b.get((x,y-1,z))==m and b.get(fixture)==piece and all((x,y+i,z) not in b for i in range(3)),
              'Signed runner hardware or dry footing changed')


def audit(host,wheel,proof):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import read,floors,distances
    p=proof.read_bytes();check(sha256(p).hexdigest()==PIN,'Exact canonical Moraine proof required')
    j=json.loads(p)
    check([list(v[0]) for v in ST.values()]==[j['control_stances'][k] for k in ('Screen Lever','Settling Gauge','Runner Ledge')]
          and list(RET)==j['return_socket'],'Signed Moraine controls moved')
    results=[]
    for path,(archive,region) in ((host,HOST),(wheel,WHEEL)):
        check(sha256(path.read_bytes()).hexdigest()==archive,'Wrong Moraine archive')
        with ZipFile(path) as z:r=z.read('region/r.-4.-3.mca')
        check(sha256(r).hexdigest()==region,'Wrong Moraine native region')
        b=read(r,(-4,-3))[1];geometry_ok(b);f=floors(b)
        hold={}
        for k,(p,_,_,_) in ST.items():
            d=distances(b,f,p)
            hold[k]=tuple(d[q] for q in [*(v[0] for v in ST.values()),RET])
        check(hold=={'screen':(0,26,58,32),'basin':(26,0,44,52),'runner':(58,44,0,78)},'Moraine dry routes changed')
        try:geometry_ok(b|{ST['basin'][2]:'stone'})
        except ValueError:pass
        else:raise AssertionError('Replaced settlement gauge accepted')
        results.append(hold)
    return {'paths':results[0],'wheel':results[1],'active':False,'boss':False,'waterWrites':False,'reward':False}


def build():
    f={}
    def fn(k,*v):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(v)+'\n'
    def js(k,v):f[k]=json.dumps(v,separators=(',',':'))+'\n'
    def c(k):return f'function {NS}:{k}'
    def gate(q):return f'execute unless {q} run return 0'
    def say(t,color='aqua'):return 'tellraw @s '+json.dumps({'text':t,'color':color})
    def xyz(loc):return ' '.join(map(str,loc))
    def center(loc):return xyz((loc[0]+.5,loc[1],loc[2]+.5))
    def at(k):return f'positioned {center(ST[k][0])} if entity @s[distance=..0.88] if {c("geometry/"+k)}'
    def cue(k):
        cells=[{'text':'Moraine Intake · ','color':'gray'}]
        for n,(site,label,_) in ACT.items():
            if site==k:cells.append({'text':'['+label+'] ','color':'gold','underlined':True,
                                    'clickEvent':{'action':'run_command','value':f'/trigger omc_input set {n}'}})
        return 'tellraw @s '+json.dumps(cells)
    regular='nonce stamp batch attest done hint here input'.split()
    gates=['score #armed '+g+' matches 1' for g in ('owca_gate','owpa_gate','omc_ctl')]+[
        'score #'+k+' ocs_ctl matches 1' for k in ('armed','geometry','room_moraine')]
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Moraine Intake: Meltwater Clarifier (OFF)'}})
    for name in ('load','tick'):
        js(f'data/minecraft/tags/function/{name}.json',{'values':[f'{NS}:{name}']})
    fn('load','scoreboard objectives add omc_ctl dummy','scoreboard objectives add omc_input trigger',
       'scoreboard objectives add omc_leave minecraft.custom:minecraft.leave_game',
       *(f'scoreboard objectives add omc_{k} dummy' for k in regular if k!='input'),c('operator/disarm'))
    fn('operator/disarm','scoreboard players set #armed omc_ctl 0',*(f'scoreboard players reset * omc_{k}' for k in regular))
    fn('operator/arm',*(gate(g) for g in gates if 'omc_ctl' not in g),'scoreboard players set #armed omc_ctl 1','return 1')
    fn('tick',gate(gates[2]),
       *(f'execute unless {g} run return run '+c('operator/disarm') for g in gates if g!=gates[2]),
       'execute as @a[scores={omc_input=1..}] at @s run '+c('request'),'scoreboard players reset @a omc_input',
       'execute as @a[scores={omc_hint=1..}] run scoreboard players set @s omc_here 0',
       f'execute as @a[{FOOT},scores={{{REQ}}}] at @s run '+c('offer'),
       'execute as @a[scores={omc_hint=1..,omc_here=0}] run scoreboard players reset @s omc_hint')
    fn('seat',*(gate(g) for g in gates),gate('dimension minecraft:overworld'),
       gate(f'entity @s[{FOOT},scores={{{REQ}}}]'),
       'execute if entity @s[nbt={Health:0.0f}] run return 0',
       *(gate(f'score @s {a} = @s {b}') for a,b in CHECKS),
       gate('score #now ocs_clock matches 0..'),gate('score @s ocs_exp > #now ocs_clock'),
       gate('score @s owzp_lv >= @s ocs_level'),gate('score @s ocs_role <= @s ocs_size'),
       'function origins_starter:authority/read',gate('score #alive ocs_ctl matches 1'),'return 1')
    fn('sync','scoreboard players add @s omc_leave 0',
       'execute unless score @s omc_stamp = @s omc_leave run return run '+c('fresh'),
       'execute unless score @s omc_nonce = @s ocs_nonce run return run '+c('fresh'))
    fn('fresh','scoreboard players operation @s omc_stamp = @s omc_leave',
       'scoreboard players operation @s omc_nonce = @s ocs_nonce',
       *(f'scoreboard players reset @s omc_{k}' for k in ('batch','attest','done','hint')),'return 1')
    fn('offer',gate(c('seat')),c('sync'),'execute if score @s omc_done = @s ocs_nonce run return 0',
       *(f'execute {at(k)} run return run '+c('offer/'+k) for k in ST))
    fn('request',gate(c('seat')),c('sync'),'execute if score @s omc_done = @s ocs_nonce run return 0',
       *(f'execute if score @s omc_input matches {n} {at(k)} run return run '+c('press/'+action)
         for n,(k,_,action) in ACT.items()))
    for n,(k,((x,y,z),m,fixture,piece)) in enumerate(ST.items(),1):
        fn('geometry/'+k,gate(f'loaded {x} {y} {z}'),gate(f'block {x} {y-1} {z} minecraft:{m}'),
           *(gate(f'block {x} {y+i} {z} minecraft:air') for i in range(3)),
           gate(f'block {xyz(fixture)} minecraft:{piece}'),'return 1')
        fn('offer/'+k,f'scoreboard players set @s omc_here {n}',
           f'execute unless score @s omc_hint matches {n} run '+cue(k),
           f'scoreboard players set @s omc_hint {n}','scoreboard players enable @s omc_input')
    def role(n):return f'execute if score @s ocs_size matches 2 unless score @s ocs_role matches {n} run return run '+say(
        f'Your partner handles this step (role {n}).','yellow')
    fn('press/fill',role(1),'scoreboard players reset @s omc_attest',f'scoreboard players set @s omc_batch {STATES.index(INITIAL)}',
       say('Fresh batch: grit 1, silt 1, clear measures 2. The Runner needs both clear measures.'))
    for act in ('coarse','fine','skim','drain'):
        if act in ('coarse','fine'):
            fn('press/'+act,role(1),'tag @a[tag=omc_operator] remove omc_operator',c('batch/'+act))
        else:
            fn('press/'+act,role(2),
               'execute if score @s ocs_size matches 1 run return run '+c('solo/'+act),c('handoff/'+act))
            fn('solo/'+act,'tag @a[tag=omc_operator] remove omc_operator',c('batch/'+act))
            fn('handoff/'+act,
               'tag @a[tag=omc_operator] remove omc_operator','tag @a[tag=omc_owner] remove omc_owner','tag @s add omc_operator',
               'scoreboard players set #count omc_ctl 0',
               f'execute as @a[distance=..82,{FOOT},scores={{ocs_size=2,ocs_role=1}}] at @s if function {NS}:seat '
               'if score @s omc_stamp = @s omc_leave if score @s omc_nonce = @s ocs_nonce '
               'if score @s ocs_nonce = @a[tag=omc_operator,limit=1] ocs_nonce '
               f'if score @s ocs_group = @a[tag=omc_operator,limit=1] ocs_group run {c("mark")}',
               f'execute if score #count omc_ctl matches 1 as @a[tag=omc_owner,limit=1] run {c("batch/"+act)}',
               f'execute if score #count omc_ctl matches 1 as @a[tag=omc_owner,limit=1] if score @s omc_batch matches {STATES.index(CLEAR)} '
               'run scoreboard players operation @s omc_attest = @a[tag=omc_operator,limit=1] omc_leave',
               'execute unless score #count omc_ctl matches 1 run '+say('Await your original screen partner and their fresh batch.','yellow'),
               'tag @a[tag=omc_operator] remove omc_operator','tag @a[tag=omc_owner] remove omc_owner')
        fn('batch/'+act,*(f'execute if score @s omc_batch matches {i} run return run {c("result/"+act+"/"+str(i))}'
                         for i in range(len(STATES))),
           'execute if entity @a[tag=omc_operator,limit=1] run '+say('No batch yet. Start at the copper screen.', 'yellow').replace('tellraw @s','tellraw @a[tag=omc_operator,limit=1]'),
           say('No batch yet. Start at the copper screen.', 'yellow'))
        for i,s in enumerate(STATES):
            new,msg=transition(act,s);g,silt,v,clog=new
            text=f'{msg} Batch: grit {g}, silt {silt}, clear measures {v}.'+(' Cloth clogged.' if clog else '')
            fn(f'result/{act}/{i}',f'scoreboard players set @s omc_batch {STATES.index(new)}',say(text),
               say(text).replace('tellraw @s','tellraw @a[tag=omc_operator,limit=1]'))
    fn('mark','tag @s add omc_owner','scoreboard players add #count omc_ctl 1')
    fn('press/judge',role(1),gate('score @s ocs_stage matches 3'),
       f'execute unless score @s omc_batch matches {STATES.index(CLEAR)} run return run '+
       say('Runner needs 2 clear measures, no grit, no silt. Check your batch; draw fresh at the screen if volume was lost.','yellow'),
       'execute if score @s ocs_size matches 1 run return run '+c('settled'),c('confirm_pair'))
    fn('confirm_pair','tag @a[tag=omc_operator] remove omc_operator','tag @a[tag=omc_owner] remove omc_owner','tag @s add omc_operator',
       'scoreboard players set #count omc_ctl 0',
       f'execute positioned {center(ST["runner"][0])} as @a[distance=..1.15,{FOOT},scores={{ocs_size=2,ocs_role=2,ocs_stage=3}}] at @s '
       f'if function {NS}:seat if score @s omc_stamp = @s omc_leave if score @s omc_nonce = @s ocs_nonce '
       'if score @s omc_leave = @a[tag=omc_operator,limit=1] omc_attest '
       f'if score @s ocs_nonce = @a[tag=omc_operator,limit=1] ocs_nonce '
       f'if score @s ocs_group = @a[tag=omc_operator,limit=1] ocs_group run {c("mark")}',
       f'execute if score #count omc_ctl matches 1 as @a[tag=omc_owner,limit=1] run {c("settled")}',
       f'execute if score #count omc_ctl matches 1 run {c("settled")}',
       'execute unless score #count omc_ctl matches 1 run '+say('Your original settling partner must stand at the Runner Ledge with you.','yellow'),
       'tag @a[tag=omc_operator] remove omc_operator','tag @a[tag=omc_owner] remove omc_owner')
    fn('settled','scoreboard players operation @s omc_done = @s ocs_nonce',
       'scoreboard players reset @s omc_batch','scoreboard players reset @s omc_attest',say('Clear feed tested. Now confirm the ordinary Runner control. No dungeon clear.'))
    return f


def export(path):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(build().items()):
            h=ZipInfo(k,date_time=(2024,1,1,0,0,0));h.compress_type=ZIP_DEFLATED;z.writestr(h,v)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('host','wheel','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();print(json.dumps(audit(a.host,a.wheel,a.proof),indent=2));export(a.output)
