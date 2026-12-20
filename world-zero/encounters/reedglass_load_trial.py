"""A closed observer and optional room check for the existing physical gangboard."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
from reedglass_gangboard import LANES,PLANK,WINCH,required
from rimecross_valley import read,floors,distances

NS='origins_reedglass_load'
PROOF='f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf'
HOST=('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92',
      '4a8fa305426aff7f5f7580cbfe37c52429b77a8163e1a7a29ee72446e782176f')
HEAD=('4ea4ca106576be0dbf9ae9738959298e1e6c6f58fc30209f583068065860e065',
      '6930c963086ad47162882595c6044fdb3554adc3dcb8a79b9d181f31481c0b3b')
TEST=(1520,68,667)
RETURN=(1503,69,681)
LEVEL='ocs_site=2,ocs_stage=1..2,ocs_level=3..10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=2,owpa_home=2,owpa_slot1=1,owzp_class=1..6,owzp_lv=3..10,owz_entry_safe=0,owca_death=0'
PAIRS=(('ocs_nonce','ocs_seen'),('ocs_group','ocs_bg'),('ocs_size','ocs_bz'),('ocs_role','ocs_br'),
       ('ocs_site','ocs_bs'),('owz_realm','ocs_bw'),('ocs_deaths','ocs_dm'))


def need(ok,msg):
    if not ok:raise ValueError(msg)


def load_inputs(host,head,proof):
    raw=proof.read_bytes()
    need(sha256(raw).hexdigest()==PROOF,'Exact Reedglass proof required')
    p=json.loads(raw)
    need(tuple(p['anchors']['test'])==TEST and tuple(p['anchors']['return'])==RETURN,'Reedglass original control or return moved')
    stand={}
    results=[]
    solid,air=required()
    for archive,(pin,reg) in ((host,HOST),(head,HEAD)):
        need(sha256(archive.read_bytes()).hexdigest()==pin,'Exact Reedglass review archive required')
        with ZipFile(archive) as z:r=z.read('region/r.2.1.mca')
        need(sha256(r).hexdigest()==reg,'Exact Reedglass native region changed')
        b=read(r,(2,1))[1]
        need(all(b.get(k)==v for k,v in solid.items()) and not set(b)&air,'Exact preserved gangboard footprint changed')
        f=floors(b)
        need(distances(b,f,tuple(p['anchors']['combine']))[RETURN]==15,'Dry assembly escape changed')
        results.append({})
        for key,L in LANES.items():
            x,y,z=L['landings'][0];a,end=L['landings']
            states={q:PLANK for q in L['plates']}
            w=b|states
            deck=tuple((x,y+1,z) for x,y,z in L['plates'])
            track=(a,*deck,end)
            need(all((abs(u[2]-v[2])==1 and u[:2]==v[:2]) for u,v in zip(track,track[1:])),
                 'Physical load trial is not one level bridge')
            feet=floors(w);d=distances(w,feet,a)
            need(d[end]==len(deck)+1,'Exact length of level bridge changed')
            catch_dist=distances(b,f,a)[end]
            need(all((x,67,z) in distances(b,f,a) for x,_,z in deck),'One-block dry recovery unavailable')
            results[-1][key]=(d[end],catch_dist,distances(w,feet,end)[WINCH])
            stand[key]=track
        need(b.get((TEST[0],TEST[1]-1,TEST[2]))=='stone_bricks','Signed test footing material changed')
    need(results[0]==results[1],'Counterhead art changes actual crossing geometry')
    return stand,{'lengthsAndDryRecovery':results[0],'dryEscapeFromCombine':15,'writesBlocks':False,'reward':False,'live':False}


def build(tracks):
    files={}
    def f(k,*s):files[f'data/{NS}/function/{k}.mcfunction']='\n'.join(s)+'\n'
    def j(k,v):files[k]=json.dumps(v,separators=(',',':'))+'\n'
    def c(k):return f'function {NS}:{k}'
    def guard(v):return f'execute unless {v} run return 0'
    def say(s,color='aqua'):return 'tellraw @s '+json.dumps({'text':s,'color':color})
    def xyz(p):return ' '.join(map(str,p))
    def center(p):return xyz((p[0]+.5,p[1],p[2]+.5))
    def at(p,r=0.7):return f'positioned {center(p)} if entity @s[distance=..{r},nbt={{OnGround:1b}}]'
    def role(n):return f'execute if score @s ocs_size matches 2 unless score @s ocs_role matches {n} run return run '+say(
        f'Role {n} handles this phase.','yellow')
    def cue(options):
        lines=[{'text':'Gangboard Load Trial · ','color':'aqua'}]
        for n,v in options:
            lines.append({'text':f'[{v}] ','color':'gold','underlined':True,
                          'clickEvent':{'action':'run_command','value':f'/trigger orl_input set {n}'}})
        return 'tellraw @s '+json.dumps(lines)
    gs=['score #armed '+g+' matches 1' for g in ('owca_gate','owpa_gate','orl_ctl','owrg_ctl')]+[
       f'score #{n} ocs_ctl matches 1' for n in ('armed','geometry','room_reedglass')]
    fields='nonce stamp owner work claim side progress west east done here hint input'.split()
    j('pack.mcmeta',{'pack':{'pack_format':48,'description':'Reedglass Gangboard Load Trial (OFF, needs existing board provider)'}})
    for k in ('load','tick'):j(f'data/minecraft/tags/function/{k}.json',{'values':[f'{NS}:{k}']})
    f('load','scoreboard objectives add orl_ctl dummy','scoreboard objectives add orl_input trigger',
      'scoreboard objectives add orl_leave minecraft.custom:minecraft.leave_game',
      *(f'scoreboard objectives add orl_{k} dummy' for k in fields if k!='input'),c('operator/disarm'))
    f('operator/disarm','scoreboard players set #armed orl_ctl 0',*(f'scoreboard players reset * orl_{k}' for k in fields))
    f('operator/arm',*(guard(g) for g in gs if 'orl_ctl' not in g),'scoreboard players set #armed orl_ctl 1','return 1')
    f('tick',guard(gs[2]),*(f'execute unless {t} run return run '+c('operator/disarm') for t in gs if t!=gs[2]),
      'execute as @a[scores={orl_input=1..}] at @s run '+c('request'),'scoreboard players reset @a orl_input',
      'execute as @a[scores={orl_side=1..2}] at @s run '+c('trace'),
      'execute as @a[scores={orl_hint=1..}] run scoreboard players set @s orl_here 0',
      f'execute as @a[gamemode=adventure,scores={{{LEVEL}}}] at @s run '+c('offer'),
      'execute as @a[scores={orl_hint=1..,orl_here=0}] run scoreboard players reset @s orl_hint')
    f('seat',*(guard(t) for t in gs),guard('dimension minecraft:overworld'),
      guard(f'entity @s[gamemode=adventure,nbt={{DeathTime:0s}},scores={{{LEVEL}}}]'),
      'execute if entity @s[nbt={Health:0.0f}] run return 0',
      *(guard(f'score @s {a} = @s {b}') for a,b in PAIRS),guard('score #now ocs_clock matches 0..'),
      guard('score @s ocs_exp > #now ocs_clock'),guard('score @s owzp_lv >= @s ocs_level'),
      guard('score @s ocs_role <= @s ocs_size'),'function origins_starter:authority/read',
      guard('score #alive ocs_ctl matches 1'),'return 1')
    f('sync','scoreboard players add @s orl_leave 0',
      'execute unless score @s orl_stamp = @s orl_leave run return run '+c('fresh'),
      'execute unless score @s orl_nonce = @s ocs_nonce run return run '+c('fresh'))
    f('fresh','scoreboard players operation @s orl_stamp = @s orl_leave','scoreboard players operation @s orl_nonce = @s ocs_nonce',
      *(f'scoreboard players reset @s orl_{k}' for k in fields if k not in ('stamp','nonce','input')),'return 1')
    f('broken','scoreboard players reset @s orl_side','scoreboard players reset @s orl_progress',
      'scoreboard players reset @s orl_hint',
      say('Load trace interrupted. Step to dry footing and restart this crossing. Any original completed crossing stays logged.','yellow'))
    solid,air=required();plates={q for L in LANES.values() for q in L['plates']}
    f('fixed',*(guard(f'loaded {xyz(q)}') for q in sorted(plates)),
      *(guard(f'block {xyz(q)} minecraft:{m}') for q,m in sorted(solid.items())),
      *(guard(f'block {xyz(q)} minecraft:air') for q in sorted(air-plates)),'return 1')
    x,y,z=TEST
    f('test_floor',guard(f'loaded {xyz(TEST)}'),guard(f'block {x} {y-1} {z} minecraft:stone_bricks'),
      guard(f'block {xyz(TEST)} minecraft:air'),guard(f'block {x} {y+1} {z} minecraft:air'),'return 1')
    f('offer',guard(c('seat')),c('sync'),'execute if score @s orl_done = @s ocs_nonce run return 0',
      f'execute {at(WINCH)} if {c("fixed")} run return run '+c('offer/winch'),
      f'execute {at(TEST)} if {c("test_floor")} run return run '+c('offer/test'),
      *(f'execute {at(seq[0])} if {c("deck/"+k)} run return run '+c('offer/'+k) for k,seq in tracks.items()))
    f('request',guard(c('seat')),c('sync'),'execute if score @s orl_done = @s ocs_nonce run return 0',
      'execute if score @s orl_side matches 1..2 run return run '+say('Finish or leave your current deck trace first.','yellow'),
      f'execute if score @s orl_input matches 5 {at(TEST)} if {c("test_floor")} run return run '+c('seal'),
      *(f'execute if score @s orl_input matches {i} {at(WINCH)} if {c("deck/"+key)} run return run '+c('claim/'+key)
        for i,key in enumerate(tracks,1)),
      *(f'execute if score @s orl_input matches {i+2} {at(seq[0])} if {c("deck/"+key)} run return run '+c('begin/'+key)
        for i,(key,seq) in enumerate(tracks.items(),1)))
    offer={
      'winch':((1,'Witness West already lowered'),(2,'Witness East already lowered')),
      'west':((3,'Start West load crossing'),),'east':((4,'Start East load crossing'),),
      'test':((5,'File both deck trials'),),
    }
    for i,(k,labels) in enumerate(offer.items(),1):
        f('offer/'+k,f'scoreboard players set @s orl_here {i}',f'execute unless score @s orl_hint matches {i} run '+cue(labels),
          f'scoreboard players set @s orl_hint {i}','scoreboard players enable @s orl_input')
    f('trace',f'execute unless {c("seat")} run return run '+c('broken'),c('sync'),
      *(f'execute if score @s orl_side matches {i} run return run '+c('trace/'+k) for i,k in enumerate(tracks,1)))
    for i,(k,seq) in enumerate(tracks.items(),1):
        laid=set(LANES[k]['plates'])
        f('deck/'+k,guard(f'score #laid owrg_ctl matches {i}'),guard(c('fixed')),
          *(guard(f'block {xyz(q)} minecraft:{PLANK if q in laid else "air"}') for q in sorted(plates)),'return 1')
        f('claim/'+k,role(1),'scoreboard players operation @s orl_claim = @s ocs_nonce',
          f'scoreboard players set @s orl_work {i}',
          say(k.title()+' deck signed at the winch. Cross level from north to south while it remains set.'))
        f('begin/'+k,role(2),'execute if score @s ocs_size matches 1 unless score @s orl_claim = @s ocs_nonce run return run '+
          say('Witness the deployed deck from the north winch before walking it.','yellow'),
          f'execute if score @s ocs_size matches 1 unless score @s orl_work matches {i} run return run '+
          say('This deck is not the one you witnessed at the winch.','yellow'),
          f'execute if score @s ocs_size matches 2 run return run {c("crew/start/"+k)}',c('start/'+k))
        f('start/'+k,f'scoreboard players set @s orl_side {i}','scoreboard players set @s orl_progress 1',
          say('Load trace active. Walk level to the south landing, one plank at a time.'))
        owner_check=(f'if score @s orl_claim = @s ocs_nonce if score @s orl_work matches {i} '
                     'if score @s orl_stamp = @s orl_leave if score @s orl_nonce = @s ocs_nonce ')
        f('crew/find/'+k,'tag @a[tag=orl_cross] remove orl_cross','tag @a[tag=orl_supervisor] remove orl_supervisor',
          'tag @s add orl_cross','scoreboard players set #count orl_ctl 0',
          f'execute positioned {center(WINCH)} as @a[distance=..0.82,nbt={{OnGround:1b}},scores={{ocs_role=1,ocs_size=2}}] at @s '
          f'if function {NS}:seat {owner_check}if score @s ocs_nonce = @a[tag=orl_cross,limit=1] ocs_nonce '
          f'if score @s ocs_group = @a[tag=orl_cross,limit=1] ocs_group run {c("mark")}',
          'tag @a[tag=orl_cross] remove orl_cross')
        f('crew/start/'+k,c('crew/find/'+k),
          'execute unless score #count orl_ctl matches 1 run return run '+say('Your original winch operator must witness this deck and stand at the winch.','yellow'),
          'scoreboard players operation @s orl_owner = @a[tag=orl_supervisor,limit=1] orl_leave',
          'tag @a[tag=orl_supervisor] remove orl_supervisor',c('start/'+k))
        f('crew/keep/'+k,c('crew/find/'+k),
          'execute unless score #count orl_ctl matches 1 run return 0',
          guard('score @s orl_owner = @a[tag=orl_supervisor,limit=1] orl_leave'),
          'tag @a[tag=orl_supervisor] remove orl_supervisor','return 1')
        f('envelope/'+k,*(f'execute positioned {center(p)} if entity @s[distance=..0.89] run return 1' for p in seq),'return 0')
        f('trace/'+k,f'execute unless {c("deck/"+k)} run return run '+c('broken'),
          f'execute unless {c("envelope/"+k)} run return run '+c('broken'),
          f'execute if score @s ocs_size matches 2 unless {c("crew/keep/"+k)} run return run '+c('broken'),
          *(f'execute if score @s orl_progress matches {n} {at(p)} run return run '+c(f'advance/{k}/{n}')
            for n,p in enumerate(seq[1:],1)))
        for n in range(1,len(seq)):
            if n!=len(seq)-1:
                f(f'advance/{k}/{n}',f'scoreboard players set @s orl_progress {n+1}')
            else:
                f(f'advance/{k}/{n}',f'scoreboard players operation @s orl_{k} = @s ocs_nonce',
                  'execute if score @s ocs_size matches 2 run scoreboard players operation @s orl_pair'+str(i)+' = @s orl_owner',
                  'scoreboard players reset @s orl_side','scoreboard players reset @s orl_progress',
                  say(k.title()+' deck load trace filed. Leave the landings clear before switching.'))
    # Pair-specific completed-branch stamps are independent; a switch
    # after the operator reconnects cannot splice disparate attendances.
    for i in (1,2):
        for k in ('load','operator/disarm','fresh'):
            name=f'data/{NS}/function/{k}.mcfunction'
            row=(f'scoreboard objectives add orl_pair{i} dummy' if k=='load' else
                 f'scoreboard players reset {"*" if k=="operator/disarm" else "@s"} orl_pair{i}')
            l=files[name].splitlines()
            l.insert(0,row);files[name]='\n'.join(l)+'\n'
    f('mark','tag @s add orl_supervisor','scoreboard players add #count orl_ctl 1')
    f('seal',role(2),guard('score @s ocs_stage matches 2'),
      'execute unless score @s orl_west = @s ocs_nonce run return run '+say('West load trace missing.','yellow'),
      'execute unless score @s orl_east = @s ocs_nonce run return run '+say('East load trace missing.','yellow'),
      'execute if score @s ocs_size matches 1 run return run '+c('finish'),c('seal_pair'))
    f('seal_pair','tag @a[tag=orl_cross] remove orl_cross','tag @a[tag=orl_supervisor] remove orl_supervisor',
      'tag @s add orl_cross','scoreboard players set #count orl_ctl 0',
      f'execute positioned {center(TEST)} as @a[distance=..1.15,nbt={{OnGround:1b}},scores={{ocs_size=2,ocs_role=1,ocs_stage=2}}] at @s '
      f'if function {NS}:seat if score @s orl_stamp = @s orl_leave if score @s orl_nonce = @s ocs_nonce '
      'if score @s ocs_nonce = @a[tag=orl_cross,limit=1] ocs_nonce if score @s ocs_group = @a[tag=orl_cross,limit=1] ocs_group '
      f'if score @s orl_leave = @a[tag=orl_cross,limit=1] orl_pair1 if score @s orl_leave = @a[tag=orl_cross,limit=1] orl_pair2 run {c("mark")}',
      f'execute if score #count orl_ctl matches 1 as @a[tag=orl_supervisor,limit=1] run {c("finish")}',
      'execute if score #count orl_ctl matches 1 run '+c('finish'),
      'execute unless score #count orl_ctl matches 1 run '+say('The same winch session must attest both crossings and regroup here. Repeat any crossing filed before reconnecting.','yellow'),
      'tag @a[tag=orl_cross] remove orl_cross','tag @a[tag=orl_supervisor] remove orl_supervisor')
    f('finish','scoreboard players operation @s orl_done = @s ocs_nonce',
      say('Both level gangboard loads recorded. Confirm the normal Diversion Gallery survey. No battle clear.'))
    return files


def export(path,files):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            i=ZipInfo(k,date_time=(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,v)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('host','head','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();tracks,results=load_inputs(a.host,a.head,a.proof)
    print(json.dumps(results,indent=2));export(a.output,build(tracks))
