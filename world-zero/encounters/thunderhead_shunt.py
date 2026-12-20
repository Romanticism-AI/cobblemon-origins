"""OFF-by-default Thunderhead Array branch shunt on exact authored floors."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

NS='origins_thunderhead_shunt'
PADS={
    'chart':((1945,137,-918),'polished_andesite','Weather Chart · select heading'),
    'vane':((1933,139,-924),'polished_andesite','High Vane · exposed branch'),
    'lee':((1932,137,-912),'tuff','Lee Sill · sheltered branch'),
    'array':((1924,138,-918),'tuff','Array Threshold · test feed'),
}
BUTTONS={'chart':((1,'Carry the Vane Feed'),(2,'Carry the Lee Feed')),
         'vane':((3,'Connect Vane'),(4,'Isolate Vane')),
         'lee':((5,'Connect Lee'),(6,'Isolate Lee')),
         'array':((7,'Test Array Feed'),)}
EX=(1918,138,-905)
PIN='c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a'
HASHES={
    'original':('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92',
                '50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0'),
    'crown':('992b9dd4293240e02878f2da1148b1650fb3086d6eeab02832577ace41ad1002',
             'b42a33b3335546020811185bc742ab8aeba3d43f31908ef469e53d31c076e230'),
}
FOOT='gamemode=adventure,nbt={OnGround:1b,DeathTime:0s}'
S='ocs_site=8,ocs_stage=1..3,ocs_level=10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=2,owpa_home=2,owpa_slot1=1,owzp_class=1..6,owzp_lv=10,owz_entry_safe=0,owca_death=0'
PAIR=(('ocs_nonce','ocs_seen'),('ocs_group','ocs_bg'),('ocs_size','ocs_bz'),('ocs_role','ocs_br'),
      ('ocs_site','ocs_bs'),('owz_realm','ocs_bw'),('ocs_deaths','ocs_dm'))


def need(ok,msg):
    if not ok:raise ValueError(msg)


def pad_ok(b):
    for (x,y,z),m,_ in PADS.values():
        need(b.get((x,y-1,z))==m and all((x,y+i,z) not in b for i in range(3)),'Signed shunt footing changed')


def audit(original,crown,proof):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import read,floors,distances
    raw=proof.read_bytes()
    need(sha256(raw).hexdigest()==PIN,'Canonical Thunderhead proof required')
    p=json.loads(raw)
    anchors=p['anchors']
    need(all(tuple(anchors[k])==PADS[s][0] for s,k in [('chart','prepare'),('vane','test'),('lee','lee_sill'),('array','combine')])
         and tuple(anchors['return'])==EX,'Review anchor changed')
    out={}
    for label,path in [('original',original),('crown',crown)]:
        pin,reg=HASHES[label]
        need(sha256(path.read_bytes()).hexdigest()==pin,'Unreviewed Thunderhead archive: '+label)
        with ZipFile(path) as z:r=z.read('region/r.3.-2.mca')
        need(sha256(r).hexdigest()==reg,'Native Thunderhead region changed')
        b=read(r,(3,-2))[1];pad_ok(b);f=floors(b)
        d={s:distances(b,f,q) for s,(q,_,_) in PADS.items()}
        out[label]={s:tuple(d[s][j[0]] for j in PADS.values())+(d[s][EX],) for s in PADS}
        need(out[label]=={'chart':(0,18,19,21,40),'vane':(18,0,17,15,34),
                         'lee':(19,17,0,14,21),'array':(21,15,14,0,19)},'Existing signed dry paths changed')
        try:pad_ok(b|{PADS['vane'][0]:'stone'})
        except ValueError:pass
        else:raise AssertionError('Blocked Vane pad must refuse')
    return {'geometry':out,'live':False,'guardian':False,'egg':False,'reward':False}


def build():
    commands={}
    def f(k,*v):commands[f'data/{NS}/function/{k}.mcfunction']='\n'.join(v)+'\n'
    def j(k,v):commands[k]=json.dumps(v,separators=(',',':'))+'\n'
    def c(k):return f'function {NS}:{k}'
    def gate(q):return f'execute unless {q} run return 0'
    def talk(msg,color='aqua'):return 'tellraw @s '+json.dumps({'text':msg,'color':color})
    def xyz(p):return ' '.join(map(str,p))
    def center(p,dy=0):return xyz((p[0]+.5,p[1]+dy,p[2]+.5))
    def near(k):return f'positioned {center(PADS[k][0])} if entity @s[distance=..0.86] if {c("geometry/"+k)}'
    def cue(buttons):
        cells=[{'text':'Thunderhead · ','color':'gray'}]
        for i,msg in buttons:
            cells.append({'text':'['+msg+'] ','color':'gold','underlined':True,
                          'clickEvent':{'action':'run_command','value':f'/trigger ots_input set {i}'}})
        return 'tellraw @s '+json.dumps(cells)
    g=['score #armed '+k+' matches 1' for k in ('owca_gate','owpa_gate','ots_ctl')]+[
       'score #'+k+' ocs_ctl matches 1' for k in ('armed','geometry','room_thunderhead')]
    state='nonce stamp plan high low done here hint input'.split()
    j('pack.mcmeta',{'pack':{'pack_format':48,'description':'Thunderhead Array: Branch Shunt (OFF)'}})
    for k in ('load','tick'):
        j(f'data/minecraft/tags/function/{k}.json',{'values':[f'{NS}:{k}']})
    f('load','scoreboard objectives add ots_ctl dummy','scoreboard objectives add ots_input trigger',
      'scoreboard objectives add ots_leave minecraft.custom:minecraft.leave_game',
      *(f'scoreboard objectives add ots_{k} dummy' for k in state if k!='input'),c('operator/disarm'))
    f('operator/arm',*(gate(t) for t in g if 'ots_ctl' not in t),'scoreboard players set #armed ots_ctl 1','return 1')
    f('clean','execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=ots.review]')
    f('operator/disarm','scoreboard players set #armed ots_ctl 0',
      *(f'scoreboard players reset * ots_{k}' for k in state),c('clean'))
    f('tick','execute unless '+g[2]+' run return run '+c('clean'),
      *(f'execute unless {t} run return run {c("operator/disarm")}' for t in g if t!=g[2]),
      'execute as @a[scores={ots_input=1..}] at @s run '+c('request'),'scoreboard players reset @a ots_input',
      'execute as @a[scores={ots_hint=1..}] run scoreboard players set @s ots_here 0',
      f'execute as @a[{FOOT},scores={{{S}}}] at @s run '+c('offer'),
      'execute as @a[scores={ots_hint=1..,ots_here=0}] run scoreboard players reset @s ots_hint',
      *(f'execute in minecraft:overworld run {c("display/"+k)}' for k in PADS))
    f('seat',*(gate(t) for t in g),gate('dimension minecraft:overworld'),gate(f'entity @s[{FOOT},scores={{{S}}}]'),
      'execute if entity @s[nbt={Health:0.0f}] run return 0',
      *(gate(f'score @s {a} = @s {b}') for a,b in PAIR),
      gate('score #now ocs_clock matches 0..'),gate('score @s ocs_exp > #now ocs_clock'),gate('score @s ocs_role <= @s ocs_size'),
      'function origins_starter:authority/read',gate('score #alive ocs_ctl matches 1'),'return 1')
    f('sync','scoreboard players add @s ots_leave 0',
      'execute unless score @s ots_stamp = @s ots_leave run return run '+c('fresh'),
      'execute unless score @s ots_nonce = @s ocs_nonce run return run '+c('fresh'))
    f('fresh','scoreboard players operation @s ots_nonce = @s ocs_nonce',
      'scoreboard players operation @s ots_stamp = @s ots_leave',
      *(f'scoreboard players reset @s ots_{k}' for k in ('plan','high','low','done','hint')),'return 1')
    f('offer',gate(c('seat')),c('sync'),'execute if score @s ots_done = @s ocs_nonce run return 0',
      *(f'execute {near(k)} run return run '+c('offer/'+k) for k in PADS))
    f('request',gate(c('seat')),c('sync'),'execute if score @s ots_done = @s ocs_nonce run return 0',
      *(f'execute if score @s ots_input matches {i} {near(k)} run return run '+c('press/'+str(i))
        for k,buttons in BUTTONS.items() for i,_ in buttons))
    for n,(k,(p,mat,label)) in enumerate(PADS.items(),1):
        x,y,z=p
        f('geometry/'+k,gate(f'loaded {xyz(p)}'),gate(f'block {x} {y-1} {z} minecraft:{mat}'),
          *(gate(f'block {x} {y+h} {z} minecraft:air') for h in range(3)),'return 1')
        f('offer/'+k,f'scoreboard players set @s ots_here {n}',f'execute unless score @s ots_hint matches {n} run '+cue(BUTTONS[k]),
          f'scoreboard players set @s ots_hint {n}','scoreboard players enable @s ots_input')
        kind=f'@e[type=minecraft:text_display,tag=ots.review,tag=ots.{k}]'
        component=json.dumps({'text':label,'color':'aqua'},ensure_ascii=False,separators=(',',':'))
        f('display/'+k,gate(f'loaded {xyz(p)}'),
          f'execute unless {c("geometry/"+k)} run return run kill {kind}',
          f'execute positioned {center(p)} unless entity @a[distance=..22] run return run kill {kind}',
          f"""execute positioned {center(p,2.4)} unless entity {kind[:-1]},distance=..0.08] run summon minecraft:text_display ~ ~ ~ {{Tags:["ots.review","ots.{k}"],billboard:"center",text:'{component}'}}""")
    def role(n):
        return f'execute if score @s ocs_size matches 2 unless score @s ocs_role matches {n} run return run '+talk(
            f'Role {n} handles this control. Work on your own branch.','yellow')
    for i,label in BUTTONS['chart']:
        f('press/'+str(i),role(1),f'scoreboard players set @s ots_plan {i}',
          talk(label+'. Connect the selected branch and explicitly isolate the other.'))
    for k,buttons in (('high',BUTTONS['vane']),('low',BUTTONS['lee'])):
        for n,(i,label) in enumerate(buttons):
            f('press/'+str(i),role(2 if k=='high' else 1),f'scoreboard players set @s ots_{k} {1-n}',talk(label+'.'))
    f('press/7',role(1),gate('score @s ocs_stage matches 3'),
      'execute unless score @s ots_plan matches 1..2 run return run '+talk('Record the intended feed at Weather Chart first.','yellow'),
      'tag @a[tag=ots_peer] remove ots_peer','tag @a[tag=ots_actor] remove ots_actor',
      'tag @s add ots_actor','scoreboard players set #count ots_ctl 0',
      'scoreboard players set #high ots_ctl -1','scoreboard players set #low ots_ctl -1',
      'execute if score @s ots_low matches 0..1 run scoreboard players operation #low ots_ctl = @s ots_low',
      'execute if score @s ocs_size matches 1 if score @s ots_high matches 0..1 run scoreboard players operation #high ots_ctl = @s ots_high',
      'execute if score @s ocs_size matches 2 run '+c('paired'),
      'execute if score @s ocs_size matches 1 run '+c('evaluate'),
      'tag @a[tag=ots_peer] remove ots_peer','tag @a[tag=ots_actor] remove ots_actor')
    array=PADS['array'][0]
    f('paired',f'execute positioned {center(array)} as @a[distance=..1.2,{FOOT},scores={{ocs_size=2,ocs_role=2,ocs_stage=3}}] at @s '
      f'if function {NS}:seat if score @s ots_stamp = @s ots_leave if score @s ots_nonce = @s ocs_nonce '
      f'if score @s ocs_nonce = @a[tag=ots_actor,limit=1] ocs_nonce if score @s ocs_group = @a[tag=ots_actor,limit=1] ocs_group run {c("mark")}',
      'execute unless score #count ots_ctl matches 1 run return run '+talk('Both original seats must meet at Array Threshold.','yellow'),
      f'execute as @a[tag=ots_peer,limit=1] if score @s ots_high matches 0..1 run scoreboard players operation #high ots_ctl = @s ots_high',
      c('evaluate'))
    f('mark','tag @s add ots_peer','scoreboard players add #count ots_ctl 1')
    f('evaluate',
      'execute if score #high ots_ctl matches -1 run return run '+talk('No Vane test. Go to the exposed High Vane and explicitly set it.','yellow'),
      'execute if score #low ots_ctl matches -1 run return run '+talk('No Lee test. Go to the sheltered Lee Sill and explicitly set it.','yellow'),
      'execute if score #high ots_ctl matches 1 if score #low ots_ctl matches 1 run return run '+c('trip'),
      'execute if score #high ots_ctl matches 0 if score #low ots_ctl matches 0 run return run '+talk('Open feed: both isolated. Connect only the selected branch.','yellow'),
      'execute if score @s ots_plan matches 1 if score #high ots_ctl matches 1 run return run '+c('finish'),
      'execute if score @s ots_plan matches 2 if score #low ots_ctl matches 1 run return run '+c('finish'),
      talk('Wrong heading: the live branch does not match Weather Chart. Correct a switch or revise the heading there.','yellow'))
    f('trip','scoreboard players reset @s ots_high','scoreboard players reset @s ots_low',
      'execute as @a[tag=ots_peer,limit=1] run scoreboard players reset @s ots_high',
      talk('Cross-feed trip: both branches were live. Revisit both to set a safe feed. The dry exits are unchanged.','yellow'))
    f('finish','scoreboard players operation @s ots_done = @s ocs_nonce',
      'execute as @a[tag=ots_peer,limit=1] run scoreboard players operation @s ots_done = @s ocs_nonce',
      talk('Single feed tested. Confirm the ordinary array control. No dungeon clear.'))
    return commands


def export(path):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(build().items()):
            i=ZipInfo(k,date_time=(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED
            z.writestr(i,v)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('original','crown','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.original,a.crown,a.proof),indent=2))
    export(a.output)
