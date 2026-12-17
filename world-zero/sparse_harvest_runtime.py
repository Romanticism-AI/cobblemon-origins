"""Private compiler for two sparse challenges. No automatic terrain or player authorization."""
import argparse
import gzip
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from profession_node import claim_denial, claim_refresh, precision
from sparse_resource_binding import CASES, bind, materialize
from stillwing_economy import snbt_string

N='origins_sparse_harvest'
O='owxg_'
NODE='@e[type=minecraft:interaction,tag=owxg.node,distance=..0.16,sort=nearest,limit=1]'
PROFILE={
 'zapdos':dict(realm=2,tier=1,level=3,tool='wooden_pickaxe',item='clay_ball',model=423250,respawn=650),
 'moltres':dict(realm=3,tier=2,level=6,tool='stone_pickaxe',item='amethyst_shard',model=423251,respawn=850),
}

def op(l,k,operator,r,j):return f'scoreboard players operation {l} {O+k} {operator} {r} {O+j}'
def setv(k,n,t='@s'):return f'scoreboard players set {t} {O+k} {n}'
def add(k,n,t='@s'):return f'scoreboard players add {t} {O+k} {n}'
def say(message):return 'tellraw @s '+json.dumps({'text':message},ensure_ascii=False)
def call(k):return f'function {N}:{k}'
def pos(v):return ' '.join(map(str,v))

def audited(folder):
    mask=(folder/'Continental-Masks.json.gz').read_bytes()
    decode=gzip.decompress(mask) if mask[:2]==b'\x1f\x8b' else mask
    records=[]
    for case in CASES:
        j=(folder/(case+'-Sparse-Job.json')).read_bytes()
        p=(folder/(case+'-Seam-Proof.json')).read_bytes()
        row=bind(case,j,p,mask)
        vox=materialize(json.loads(j),json.loads(decode),row['realm'])
        x,y,z=row['stand_feet']
        row['standing_support']='minecraft:'+vox[x,y-1,z]
        records.append(row)
    return records

def build(rows=()):
    f={}
    def fn(k,*ls):f[k]='\n'.join(ls)+'\n'
    if not rows:
        fn('load','scoreboard objectives add owxg_gate dummy')
        fn('tick','return 0')
        return f
    keys='id rank owner lock last due hits now delta q swing okay cycle paid'.split()
    fn('load',*[f'scoreboard objectives add {O+k} dummy' for k in keys],
       'scoreboard objectives add owxg_gate dummy',add('id',0,'#next'),
       *[f'scoreboard players add #{p} owxg_gate 0' for p in PROFILE])
    tick=[]
    for row in rows:
        if any(row['switches'].values()) or row['stage']!='off_private_sparse_proof':raise ValueError('Not an inactive authoritative binding')
        realm=row['realm'];p=PROFILE[realm];r=p['realm'];k=row['job_id']
        sx,sy,sz=row['stand_feet'];bx,by,bz=row['host']
        entity=(sx+.5+.37*(bx-sx),sy,sz+.5+.37*(bz-sz))
        holder=f'#{k}'
        gate=f'if score #build owz_state matches 2 if score {holder} owzs_stage matches 2 if score #{realm} owxg_gate matches 1'
        actor=f'@s[type=minecraft:player,tag=owxg.qual{r},gamemode=adventure,x={sx+.5},y={sy},z={sz+.5},distance=..0.79,scores={{owz_realm={r},owzc_level={p["level"]}..,owxg_rank={p["tier"]}..,owxg_swing=0}}]'
        permit=f'@a[tag=owxg.qual{r},gamemode=adventure,distance=..12,scores={{owz_realm={r},owzc_level={p["level"]}..,owxg_rank={p["tier"]}..}}]'
        tool=f'minecraft:{p["tool"]}[custom_data~{{origins_sparse:{{realm:{r},tier:{p["tier"]},mining_tool:1b}}}}]'
        live=f'if block {pos(row["host"])} {row["host_block"]} if block {sx} {sy-1} {sz} {row["standing_support"]} if block {sx} {sy} {sz} minecraft:air if block {sx} {sy+1} {sz} minecraft:air if block {bx} {by+1} {bz} minecraft:air'
        tick.extend([
            f'execute in minecraft:overworld positioned {pos(entity)} {gate} as {permit} run scoreboard players add @s owxg_swing 0',
            f'execute in minecraft:overworld positioned {pos(entity)} {gate} if loaded ~ ~ ~ {live} if entity {permit} run '+call(f'install/{realm}'),
            f'execute in minecraft:overworld {gate} {live} as @e[type=minecraft:interaction,tag=owxg.r{r}] at @s run '+call(f'node/{realm}'),
            f'execute in minecraft:overworld positioned {pos(entity)} {gate} as {permit} at @s if score @s owxg_swing matches 1.. run scoreboard players remove @s owxg_swing 1'])
        fn(f'install/{realm}',
           f'execute unless entity {NODE} run summon minecraft:interaction ~ ~ ~ {{width:.65f,height:1.2f,response:1b,Tags:["owxg.node","owxg.r{r}"]}}',
           f'execute as {NODE} unless score @s owxg_due matches 0.. run '+call('init'))
        fn(f'node/{realm}',
           'execute if score @s owxg_due matches 1.. if score @s owxg_due <= #global owxg_now run '+call('reset'),
           'execute if score @s owxg_owner matches 1.. if score @s owxg_lock <= #global owxg_now run '+call('release'),
           'execute if score #global owxg_delta matches 0 if score @s owxg_due matches 0 unless score @s owxg_owner matches 1.. run particle minecraft:happy_villager ~ ~0.5 ~ .12 .12 .12 0 1 normal @a[distance=..8]',
           'execute if score #global owxg_delta matches 0 if score @s owxg_due matches 1.. run particle minecraft:smoke ~ ~0.35 ~ .12 .12 .12 0 1 normal @a[distance=..8]',
           f'execute if data entity @s attack on attacker if entity {actor} if items entity @s weapon.mainhand {tool} run '+call(f'hit/{realm}'),
           'data remove entity @s attack',
           op('@s','delta','=','#global','now'),op('@s','delta','-=','@s','last'),
           'execute if score @s owxg_owner matches 1.. if score @s owxg_delta matches 7..13 run particle minecraft:crit ~ ~0.65 ~ .08 .14 .08 0 2 normal @a[distance=..7]')
        fn(f'hit/{realm}',
           f'execute if score {NODE} owxg_due matches 1.. run return 0',
           claim_denial(NODE,O,say('This seam has a claimant.')),
           f'execute if score {NODE} owxg_hits matches 2 unless function {N}:space run return run '+say('Leave one slot free.'),
           f'execute unless score @s owxg_id matches 1.. run '+call('identity'),
           *claim_refresh(NODE,op,add,100),setv('swing',6),*precision(NODE,O,op,add),add('hits',1,NODE),
           f'execute if score {NODE} owxg_hits matches 3 run '+call(f'pay/{realm}'))
        payout=[]
        for q in (1,2,3):
            name=snbt_string(json.dumps({'text':row['label']+f' Q{q}'},ensure_ascii=False))
            item=f'minecraft:{p["item"]}[custom_model_data={p["model"]},custom_data={{origins_sparse:{{source:"{row["id"]}",realm:{r},tier:{p["tier"]},quality:{q}}}}},custom_name={name}]'
            payout.append(f'execute if score {NODE} owxg_q matches {q} store success score @s owxg_okay run give @s {item} 1')
        fn(f'pay/{realm}',
           f'execute if score {NODE} owxg_paid = {NODE} owxg_cycle run return 0',
           f'execute unless score {NODE} owxg_owner = @s owxg_id run return 0',
           f'execute unless score {NODE} owxg_hits matches 3 run return 0',
           setv('okay',0),*payout,
           f'execute unless score @s owxg_okay matches 1 run return run scoreboard players set {NODE} owxg_hits 2',
           op(NODE,'paid','=',NODE,'cycle'),op(NODE,'due','=','#global','now'),add('due',p['respawn'],NODE),
           f'execute as {NODE} run '+call('release'))
    fn('tick','execute store result score #global owxg_now run time query gametime',
       op('#global','delta','=','#global','now'),setv('now',10,'#step'),op('#global','delta','%=','#step','now'),*tick,
       'execute in minecraft:overworld as @e[type=minecraft:interaction,tag=owxg.node] if data entity @s attack run data remove entity @s attack')
    fn('identity',add('id',1,'#next'),op('@s','id','=','#next','id'))
    fn('init',setv('cycle',1),setv('paid',0),setv('due',0),call('release'))
    fn('reset',add('cycle',1),setv('due',0),call('release'))
    fn('release',*[setv(k,v) for k,v in [('owner',0),('lock',0),('last',0),('hits',0),('q',1)]])
    slots=[f'{s}.{i}' for s,n in [('inventory',27),('hotbar',9)] for i in range(n)]
    fn('space',setv('okay',0),*[f'execute unless items entity @s {s} * run '+setv('okay',1) for s in slots],
       'return run scoreboard players get @s owxg_okay')
    return f

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--proof-folder',type=Path)
    a=p.parse_args()
    rows=audited(a.proof_folder) if a.proof_folder else []
    data=build(rows)
    with ZipFile(a.output,'w',ZIP_DEFLATED) as z:
        def write(name,text):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),text,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · sparse harvest challenge, gates off'}}))
        for tag in ('load','tick'):write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[N+':'+tag]}))
        for k,v in sorted(data.items()):write(f'data/{N}/function/{k}.mcfunction',v)
        if rows:write('origins-sparse-harvest-evidence.json',json.dumps(rows,sort_keys=True,ensure_ascii=False))
if __name__=='__main__':main()
