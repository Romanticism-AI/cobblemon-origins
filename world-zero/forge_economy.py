"""Dormant 4–6 mining/Blacksmith datapack. Locations must come from authored voxels."""
import argparse
import hashlib
import json
from itertools import combinations_with_replacement
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from stillwing_economy import snbt_string
from profession_node import claim_denial, claim_refresh, precision

N='origins_forge'
O='owzf_'
NODE='@e[type=minecraft:interaction,tag=owzf.seam,distance=..0.2,sort=nearest,limit=1]'
PICK='minecraft:stone_pickaxe[custom_data~{origins_forge:{tier:2}}]'
PICK_STACK="minecraft:stone_pickaxe[custom_model_data=423215,custom_data={origins_forge:{tier:2}},unbreakable={},custom_name='{\"text\":\"Moraine Pick\"}']"
REALMS={'Articuno':1,'Zapdos':2,'Moltres':3}
ORE={
    'Articuno':('Frostiron Ore','Frostiron Ingot','minecraft:iron_ore'),
    'Zapdos':('Stormcopper Ore','Stormcopper Ingot','minecraft:copper_ore'),
    'Moltres':('Cinderiron Ore','Cinderiron Ingot','minecraft:deepslate_iron_ore'),
}

def op(l,k,operator,r,j):return f'scoreboard players operation {l} {O+k} {operator} {r} {O+j}'
def add(k,n,t='@s'):return f'scoreboard players add {t} {O+k} {n}'
def setv(k,n,t='@s'):return f'scoreboard players set {t} {O+k} {n}'
def say(text):return 'tellraw @s '+json.dumps({'text':text},ensure_ascii=False)
def call(k):return f'function {N}:{k}'
def give(base,realm,q,name,kind):
    text=snbt_string(json.dumps({'text':name},ensure_ascii=False))
    return f'give @s minecraft:{base}[custom_model_data={423213 if kind=='ore' else 423214},custom_data={{origins_forge:{{realm:{realm},quality:{q},{kind}:1b}}}},custom_name={text}] 1'
def pos(v):return ' '.join(str(i) for i in v)

def placements(manifest, checked_voxels):
    if manifest is None:return []
    content=checked_voxels.read_bytes()
    data=json.loads(content)
    if manifest['schema']!='origins-forge-layout/1' or manifest['voxel_sha256']!=hashlib.sha256(content).hexdigest():
        raise ValueError('Manifest must match the exact reviewed voxel artifact')
    vox={tuple(row[:3]):row[3] for row in data['voxels']}
    reached={tuple(row) for row in data['reachable_feet']}
    if not manifest['realms']:raise ValueError('No reviewed realm')
    found=[]; realms=set(); seen=set()
    for site in manifest['realms']:
        realm=site['realm']; forge=tuple(site['forge_feet']); nodes=[]
        if realm in realms or realm not in REALMS or site['level_band']!=[4,6]:raise ValueError('Invalid or duplicate 4–6 realm')
        realms.add(realm)
        if forge not in reached or not site['seams']:raise ValueError('Forge and at least one seam must be verified')
        for seam in site['seams']:
            target=tuple(seam['ore']);feet=tuple(seam['feet'])
            if target in seen or vox.get(target)!=ORE[realm][2] or feet not in reached or feet[1]-target[1] not in (0,1) or abs(target[0]-feet[0])+abs(target[2]-feet[2])!=1:
                raise ValueError(f'Illegal vein {target} or approach {feet}')
            seen.add(target);nodes.append((target,feet))
        found.append((realm,forge,nodes))
    return found

def build(sites=()):
    f={}
    def fn(k,*ls):f[k]='\n'.join(ls)+'\n'
    keys='id mining uses owner lock last due hits now delta q swing count okay work'.split()
    fn('load',*[f'scoreboard objectives add {O+k} '+('trigger' if k=='work' else 'dummy') for k in keys],add('id',0,'#next'),setv('now',10,'#step'))
    articuno=any(realm=='Articuno' for realm,_,_ in sites)
    if articuno:
        f['load']+=''.join(f'scoreboard objectives add owzf_recover{q} dummy\n' for q in (1,2,3))
    work=[]; install=[]
    for realm,forge,nodes in sites:
        r=REALMS[realm]
        for i,(target,feet) in enumerate(nodes):
            x,y,z=feet;tx,_,tz=target
            entity=(x+.5+.4*(tx-x),y,z+.5+.4*(tz-z))
            tag=f'owzf.seam{r}_{i}'
            install.extend([
                f'execute positioned {pos(entity)} if loaded ~ ~ ~ if entity @a[gamemode=adventure,distance=..22,scores={{owz_realm={r}}}] if block {pos(target)} {ORE[realm][2]} unless entity @e[type=minecraft:interaction,tag={tag},distance=..0.2] run summon minecraft:interaction ~ ~ ~ {{width:0.8f,height:1.35f,response:1b,Tags:["owzf.seam","owzf.realm{r}","{tag}"]}}',
                f'execute positioned {pos(entity)} as @e[type=minecraft:interaction,tag={tag},distance=..0.2] unless score @s owzf_due matches 0.. run '+call('reset')])
        zone=f'x={forge[0]+.5},y={forge[1]},z={forge[2]+.5},distance=..4,scores={{owz_realm={r}}}'
        if realm=='Articuno':
            work.append(f'execute if entity @s[{zone}] if score @s owzf_work matches 4 if score @s om_paid matches 1 if score @s owzc_level matches 3.. run '+call('qualify'))
            # A qualified miner with mixed leftover grades can fund maintenance,
            # but this explicit recovery order always discards quality to Q1.
            work.append(f'execute if entity @s[tag=owzf.qualified,{zone}] if score @s owzf_work matches 8 run '+call('smelt/frostiron_recovery'))
            selectors={q:f'minecraft:raw_iron[custom_model_data=423213,custom_data={{origins_forge:{{realm:1,quality:{q},ore:1b}}}}]' for q in (1,2,3)}
            pairs=list(combinations_with_replacement(selectors,2))
            route=[
                'execute unless score @s owzf_mining matches 1.. run return 0',
                'execute unless score @s owzf_id matches 1.. run return 0',
                'execute unless score @s owzf_uses matches 0..2 run return run '+say('Recovery smelting is for a Moraine Pick with fewer than three uses.'),
                'execute unless items entity @s weapon.mainhand minecraft:stone_pickaxe[custom_model_data=423215,custom_data={origins_forge:{tier:2}}] run return run '+say('Hold the Moraine Pick.'),
            ]
            for q,selector in selectors.items():
                route.append(f'execute store result score @s owzf_recover{q} run clear @s {selector} 0')
            for a,b in pairs:
                condition=(f'if score @s owzf_recover{a} matches 2..' if a==b else
                           f'if score @s owzf_recover{a} matches 1.. if score @s owzf_recover{b} matches 1..')
                route.append(f'execute {condition} run return run '+call(f'smelt/recovery/{a}{b}'))
                costs=((a,2),) if a==b else ((a,1),(b,1))
                fn(f'smelt/recovery/{a}{b}',
                   f'execute unless function {N}:space run return run '+say('Make room for the finished ingot. Nothing spent.'),
                   'execute store success score @s owzf_okay run '+give('iron_ingot',1,1,'Frostiron Ingot Q1','ingot'),
                   'execute unless score @s owzf_okay matches 1 run return 0',
                   *(f'clear @s {selectors[q]} {n}' for q,n in costs),
                   say('Recovery smelt: two Frostiron Ore spent for one Q1 Ingot. Use order 5 to repair.'))
            fn('smelt/frostiron_recovery',*route,say('Need two genuine Frostiron Ore of any grades. Nothing spent.'))
        for q in (1,2,3):
            work.append(f'execute if entity @s[tag=owzf.qualified,{zone}] if score @s owzf_work matches {4+q} run '+call(f'repair/{r}/{q}'))
            stock=f'minecraft:iron_ingot[custom_data~{{origins_forge:{{realm:{r},quality:{q},ingot:1b}}}}]'
            fn(f'repair/{r}/{q}',
               f'execute unless items entity @s weapon.mainhand {PICK} run return run '+say('Hold the Moraine Pick.'),
               'execute unless score @s owzf_uses matches ..17 run return run '+say('The pick is already ready.'),
               f'execute store result score @s owzf_count run clear @s {stock} 0',
               f'execute unless score @s owzf_count matches 1.. run return run '+say('Need a matching ingot.'),
               f'clear @s {stock} 1',add('uses',6+q*2),'execute if score @s owzf_uses matches 19.. run '+setv('uses',18),
               say('A matching ingot restored work uses.'))
            work.append(f'execute if entity @s[tag=owzf.qualified,{zone}] if score @s owzf_work matches {q} run '+call(f'smelt/{r}/{q}'))
            ore=f'minecraft:raw_iron[custom_data~{{origins_forge:{{realm:{r},quality:{q},ore:1b}}}}]'
            fn(f'smelt/{r}/{q}',
               f'execute store result score @s owzf_count run clear @s {ore} 0',
               f'execute unless score @s owzf_count matches 2.. run return run '+say(f'Need two {ORE[realm][0]} Q{q}.'),
               f'execute unless function {N}:space run return run '+say('Make room for the finished ingot.'),
               'execute store success score @s owzf_okay run '+give('iron_ingot',r,q,ORE[realm][1]+f' Q{q}','ingot'),
               'execute unless score @s owzf_okay matches 1 run return 0',
               f'clear @s {ore} 2',say('Blacksmith: one finished ingot.'))
    fn('install',*install) if sites else fn('install',say('Forge is dormant: no verified 4–6 placements.'))
    fn('tick','execute store result score #global owzf_now run time query gametime',
       op('#global','delta','=','#global','now'),op('#global','delta','%=','#step','now'),
       'execute if score #build owz_state matches 2 in minecraft:overworld run '+call('install'),
       'execute if score #build owz_state matches 2 in minecraft:overworld as @e[type=minecraft:interaction,tag=owzf.seam] at @s run '+call('node'),
       'execute if score #build owz_state matches 2 as @a[gamemode=adventure,scores={owz_realm=1..3}] at @s if dimension minecraft:overworld run '+call('player')) if sites else fn('tick','return 0')
    fn('player','scoreboard players enable @s owzf_work','execute if score @s owzf_swing matches 1.. run scoreboard players remove @s owzf_swing 1',*work,setv('work',0))
    fn('space',setv('okay',0),*[f'execute unless items entity @s {slot}.{i} * run '+setv('okay',1) for slot,n in [('hotbar',9),('inventory',27)] for i in range(n)],'return run scoreboard players get @s owzf_okay')
    fn('release',setv('owner',0),setv('lock',0),setv('hits',0),setv('last',0),setv('q',1))
    fn('reset',setv('due',0),call('release'))
    fn('node',
      'execute if score @s owzf_due matches 1.. if score @s owzf_due <= #global owzf_now run '+call('reset'),
      'execute if score @s owzf_owner matches 1.. if score @s owzf_lock <= #global owzf_now run '+call('release'),
      'execute if score #global owzf_delta matches 0 if score @s owzf_due matches 0 unless score @s owzf_owner matches 1.. run particle minecraft:happy_villager ~ ~0.35 ~ .15 .16 .15 0 1 normal @a[distance=..7]',
      'execute if score #global owzf_delta matches 0 if score @s owzf_due matches 1.. run particle minecraft:smoke ~ ~0.35 ~ .15 .16 .15 0 1 normal @a[distance=..7]',
      *[f'execute if entity @s[tag=owzf.realm{r}] if data entity @s attack on attacker if entity @s[tag=owzf.qualified,gamemode=adventure,distance=..4.5,scores={{owz_realm={r}}}] run '+call(f'hit/{r}') for r in REALMS.values()],
      'data remove entity @s attack',
      op('@s','delta','=','#global','now'),op('@s','delta','-=','@s','last'),
      'execute if score @s owzf_owner matches 1.. if score @s owzf_delta matches 7..13 run particle minecraft:crit ~ ~0.75 ~ .08 .14 .08 0 2 normal @a[distance=..7]')
    for realm,r in REALMS.items():
        fn(f'hit/{r}',
           f'execute unless items entity @s weapon.mainhand {PICK} run return 0',
           'execute unless score @s owzf_mining matches 1.. run return 0',
           'execute unless score @s owzf_id matches 1.. run return 0',
           'execute unless score @s owzf_swing matches 0 run return 0',
           'execute unless score @s owzf_uses matches 1.. run return run '+say('Restore the pick at the forge.'),
           f'execute if score {NODE} owzf_due matches 1.. run return 0',
           claim_denial(NODE,O,say('The seam is reserved.')),
           f'execute if score {NODE} owzf_hits matches 2 unless function {N}:space run return run '+say('Make room for ore.'),
           *claim_refresh(NODE,op,add,100),setv('swing',6),*precision(NODE,O,op,add),add('hits',1,NODE),'scoreboard players remove @s owzf_uses 1',
           f'execute if score {NODE} owzf_hits matches 3 run '+call(f'ore/{r}'))
        fn(f'ore/{r}',*[f'execute if score {NODE} owzf_q matches {q} run '+give('raw_iron',r,q,ORE[realm][0]+f' Q{q}','ore') for q in (1,2,3)],
           op(NODE,'due','=','#global','now'),add('due',800,NODE),f'execute as {NODE} run '+call('release'))
    # Caller must be an operator or realm progression function, never a trigger.
    fn('qualify', 'execute if entity @s[tag=owzf.qualified] run return 0',
       f'execute unless function {N}:space run return run '+say('Make room for the Moraine Pick.'),
       'execute store success score @s owzf_okay run give @s '+PICK_STACK+' 1',
       'execute unless score @s owzf_okay matches 1 run return 0',setv('uses',18),
       'tag @s add owzf.qualified',add('id',1,'#next'),op('@s','id','=','#next','id'),setv('mining',1),setv('swing',0),
       say('Earned Mining Tier II: Moraine Pick delivered. Shape quality-matched ingots and maintain the pick here.'+
           (' If stranded below three uses, recovery smelt: /trigger owzf_work set 8 (two ores for one Q1 Ingot).' if articuno else '')))
    return f

def main():
    p=argparse.ArgumentParser()
    p.add_argument('target',type=Path)
    p.add_argument('--layout',type=Path)
    p.add_argument('--checked-voxels',type=Path)
    a=p.parse_args()
    if bool(a.layout)!=bool(a.checked_voxels):p.error('Supply both layout and audited voxel artifact or neither (dormant).')
    f=build(placements(json.loads(a.layout.read_text()) if a.layout else None,a.checked_voxels))
    with ZipFile(a.target,'w',ZIP_DEFLATED) as z:
        def write(name,data):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Mining and Blacksmithing 4–6'}}))
        for k in ('load','tick'):write('data/minecraft/tags/function/'+k+'.json',json.dumps({'values':[N+':'+k]}))
        for k,v in sorted(f.items()):write(f'data/{N}/function/{k}.mcfunction',v)
if __name__=='__main__':main()
