"""Whiteout Crosswind Survey: dormant field puzzle pinned to the canonical arrival hall."""
import argparse
from collections import deque
from hashlib import sha256
import json
from math import floor,dist
from pathlib import Path

JOB='030ea059925c8cdeb712010e6ecb0d1f063b5f1424ca1dc45d0082d8ff712156'
PROOF='8f927113e17f63ed67f4202fe65133cf237128bcd86f197fcb11f228a8ce54a0'
HALL=(-641,159,-2329)
REAR=(-626,159,-2329)
FEATURES={
    'wall':((-640,159,-2332),(-631,162,-2334),'copper_block'),
    'vault':((-638,159,-2327),(-639,169,-2329),'packed_ice'),
}
COMMANDS={'wall':FEATURES['wall'][0],'vault':FEATURES['vault'][0],
    'right':(-632,159,-2330),'reverse':(-632,159,-2327)}
LABELS={'wall':'Wall Reader','vault':'Vault Reader',
        'right':'Copper Wall / Ice Vault','reverse':'Ice Wall / Copper Vault'}
NS='origins_crosswind'
GROUND={'stone','tuff','calcite','andesite','polished_tuff','deepslate_bricks','packed_ice','snow_block'}

def verify(job_file,proof_file):
    job_raw=job_file.read_bytes();p_raw=proof_file.read_bytes()
    if sha256(job_raw).hexdigest()!=JOB or sha256(p_raw).hexdigest()!=PROOF:
        raise ValueError('unreviewed canonical Whiteout source')
    job=json.loads(job_raw);p=json.loads(p_raw)
    if (job['mask_sha256']!=p['job_mask_sha256'] or tuple(p['anchors']['hall'])!=HALL
            or tuple(p['anchors']['arrival'])!=REAR
            or p['installed'] or p['new_runtime']):
        raise ValueError('source boundary mismatched')
    v={}
    for chunk in job['chunks']:
        for u,w,lo,hi,m in chunk['columns']:
            for y in range(lo,hi+1):v[chunk['cx']*16+u,y,chunk['cz']*16+w]=m
    def walk(start):
        q=deque([start]);steps={start:0}
        while q:
            x,y,z=q.popleft()
            for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                for h in (y,y-1,y+1):
                    k=(a,h,b)
                    if k in steps or v.get((a,h-1,b)) not in GROUND or k in v or (a,h+1,b) in v:continue
                    if h>y and (x,y+2,z) in v:continue
                    if h<y and (a,y+1,b) in v:continue
                    steps[k]=steps[x,y,z]+1;q.append(k)
        return steps
    def first(start,target):
        x,y,z=start
        a=(x+.5,y+1.62,z+.5);b=tuple(n+.5 for n in target)
        n=round(dist(a,b)*20)
        for k in range(1,n+1):
            t=k/n;curr=tuple(floor(u+(w-u)*t) for u,w in zip(a,b))
            if curr in v:return curr,v[curr]
        return None
    eye={}
    for key,(seat,target,material) in FEATURES.items():
        result=first(seat,target)
        if result!=(target,material):raise ValueError(('lost authored clue',key,result))
        eye[key]={'seat':seat,'first_hit':target,'material':material}
    steps=walk(HALL)
    if REAR not in steps:raise ValueError('lost rear path')
    outbound={k:steps[pos] for k,pos in COMMANDS.items()}
    reverse={k:walk(pos)[HALL] for k,pos in COMMANDS.items()}
    return {'schema':'origins/whiteout-crosswind/offline-v1','sparse_job_sha256':JOB,
        'provenance_sha256':PROOF,'hall':HALL,'rear':REAR,'controls':COMMANDS,
        'steps_from_hall':outbound,'steps_back':reverse,'eye_hits':eye,
        'writes_voxels':False,'native_victory':False,'installed':False}

class Pair:
    def __init__(self,group,ticket,roster):
        self.group,self.ticket,self.roster=group,ticket,tuple(roster)
        self.read=set();self.complete=False
    def observe(self,actor,station,group,ticket):
        if (group,ticket)!=(self.group,self.ticket) or actor not in self.roster:return False
        if station!=('wall','vault')[self.roster.index(actor)]:return False
        self.read.add(actor);return True
    def decide(self,actor,peer,answer,group,ticket,near=True):
        if (group,ticket)!=(self.group,self.ticket) or not near or self.complete:return False
        if (actor,peer)!=self.roster or len(self.read)!=2 or answer!='right':return False
        self.complete=True;return True

def build(out,proof,hooks=False):
    def put(p,s):
        f=out/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s+'\n')
    def js(p,o):put(p,json.dumps(o,ensure_ascii=False,indent=2))
    def fn(p,s):put(f'data/{NS}/function/'+p+'.mcfunction',s)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Whiteout Crosswind Survey (canonical optional field puzzle)'}})
    js('survey-evidence.json',dict(proof,active_hooks=hooks))
    for n in ('load','tick'):js('data/minecraft/tags/function/'+n+'.json',{'values':[NS+':'+n] if hooks else []})
    fields=('ctl','group','run','role','expiry','seen','bindg','bindr','read','done','clock')
    fn('load','\n'.join([*(f'scoreboard objectives add owf_{n} dummy' for n in fields),
                         'scoreboard players set #armed owf_ctl 0']))
    ready='if score #build owz_state matches 2 if score #armed owf_ctl matches 1 if score #now owf_clock matches 0..'
    fn('tick','\n'.join(['execute store result score #now owf_clock run time query gametime',
        f'execute in minecraft:overworld positioned {HALL[0]} {HALL[1]} {HALL[2]} {ready} if entity @a[distance=..42,scores={{owz_realm=1}}] run function {NS}:markers']))
    fn('admit',f'''execute unless score @s owf_seen matches 0.. run scoreboard players set @s owf_seen 0
execute at @s if dimension minecraft:overworld positioned {HALL[0]} {HALL[1]} {HALL[2]} {ready} if score @s owf_group matches 1.. if score @s owf_role matches 1..2 if score @s owf_run > @s owf_seen if score @s owf_expiry > #now owf_clock if entity @s[distance=..42,gamemode=!spectator,scores={{owz_realm=1}}] run function {NS}:bind''')
    fn('bind','''scoreboard players operation @s owf_seen = @s owf_run
scoreboard players operation @s owf_bindg = @s owf_group
scoreboard players operation @s owf_bindr = @s owf_role
scoreboard players set @s owf_read 0
scoreboard players set @s owf_done 0''')
    fn('revoke','\n'.join(f'scoreboard players reset @s owf_{n}' for n in ('group','run','role','expiry','bindg','bindr','read','done')))
    fields='if score @s owf_run = @s owf_seen if score @s owf_group = @s owf_bindg if score @s owf_role = @s owf_bindr if score @s owf_expiry > #now owf_clock'
    lines=[]
    for key,(x,y,z) in COMMANDS.items():
        tag='owf_'+key
        label=json.dumps({'text':LABELS[key],'color':'aqua'},ensure_ascii=False,separators=(',',':'))
        lines.extend([
            f'execute positioned {x+.5} {y} {z+.5} unless entity @e[type=interaction,tag={tag},distance=..0.2] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.0f,height:1.9f,response:1b}}',
            f"execute positioned {x+.5} {y+1.5} {z+.5} unless entity @e[type=text_display,tag={tag}_label,distance=..0.2] run summon text_display ~ ~ ~ {{Tags:[\"{tag}_label\"],billboard:\"center\",alignment:\"center\",text:'{label}'}}"])
        js(f'data/{NS}/advancement/{key}.json',{'criteria':{'touch':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':{'nbt':'{Tags:["'+tag+'"]}','type':'minecraft:interaction'}}}},'rewards':{'function':NS+':'+key}})
        role=2 if key=='vault' else 1
        fn(key,f'advancement revoke @s only {NS}:{key}\nexecute at @s if dimension minecraft:overworld positioned {x+.5} {y} {z+.5} {ready} if entity @s[distance=..2.65,gamemode=!spectator,scores={{owz_realm=1,owf_group=1..,owf_run=1..,owf_role={role},owf_done=0}}] {fields} run function {NS}:event/{key}')
    fn('markers','\n'.join(lines))
    fn('event/wall','scoreboard players set @s owf_read 1\ntitle @s actionbar {"text":"El cobre marca el muro bajo. Compáralo con el lector de la bóveda.","color":"aqua"}')
    fn('event/vault','scoreboard players set @s owf_read 1\ntitle @s actionbar {"text":"El hielo compacto corta la luz en la bóveda. Reúnete con tu compañero.","color":"aqua"}')
    fn('event/reverse','title @s actionbar {"text":"Los materiales están al revés. Volved a mirar los marcadores.","color":"yellow"}')
    fn('event/right',f'''tag @a[tag=owf_actor] remove owf_actor
tag @a[tag=owf_peer] remove owf_peer
tag @s add owf_actor
scoreboard players set #matches owf_ctl 0
execute if score @s owf_read matches 1 as @a[distance=..3.2,gamemode=!spectator,scores={{owz_realm=1,owf_role=2,owf_read=1,owf_done=0}}] at @s if dimension minecraft:overworld {fields} if score @s owf_group = @a[tag=owf_actor,limit=1] owf_group if score @s owf_run = @a[tag=owf_actor,limit=1] owf_run run function {NS}:match
execute if score #matches owf_ctl matches 1 run function {NS}:record
execute unless score #matches owf_ctl matches 1 run title @s actionbar {{"text":"Cada lector debe aportar su vista y estar aquí para confirmar.","color":"yellow"}}
tag @a[tag=owf_actor] remove owf_actor
tag @a[tag=owf_peer] remove owf_peer''')
    fn('match','tag @s add owf_peer\nscoreboard players add #matches owf_ctl 1')
    fn('record','''scoreboard players set @s owf_done 1
scoreboard players set @a[tag=owf_peer,limit=1] owf_done 1
title @s actionbar {"text":"Crosswind Survey: lectura de ambos registrada","color":"green"}
title @a[tag=owf_peer,limit=1] actionbar {"text":"Crosswind Survey: lectura de ambos registrada","color":"green"}''')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('job',type=Path);p.add_argument('proof',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--isolated-private-hooks',action='store_true')
    a=p.parse_args();build(a.output,verify(a.job,a.proof),a.isolated_private_hooks)
