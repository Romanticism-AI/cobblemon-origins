"""Minecraft 1.21.1 compiler: shared Frostpine harvest and Keeper's Store repairs."""
import argparse, json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

N='stillwing_economy'
O='owze_'
READY='if score #build owz_state matches 2'
PLAYER='@s[gamemode=!spectator,scores={owz_realm=1}]'
NODE='@e[type=minecraft:interaction,tag=owze.tree,sort=nearest,limit=1,distance=..0.2]'
SHOP='x=151.5,y=112,z=106.5,distance=..4'
AXE='minecraft:wooden_axe[custom_data~{stillwing:{tool:1b}}]'
WOOD='minecraft:stick[custom_data~{stillwing:{timber:1b}}]'
KIT='minecraft:paper[custom_data~{stillwing:{kit:1b}}]'
FINE='minecraft:paper[custom_data~{stillwing:{kit:1b,fine:1b}}]'
FUNCTIONS={}
def fn(k,*ls): FUNCTIONS[k]='\n'.join(ls)+'\n'
def call(k):return 'function '+N+':'+k
def tell(s):return 'tellraw @s '+json.dumps({'text':s},ensure_ascii=False)
def guard(c,msg):return 'execute unless '+c+' run return run '+tell(msg)
def snbt_string(value):
    # SNBT quoted strings accept an escaped delimiter or backslash, but not JSON's \u.
    return "'" + value.replace(chr(92), chr(92)*2).replace("'", chr(92)+"'") + "'"
def give(base,cmd,payload,name,extra=''):
    text=snbt_string(json.dumps({'text':name},ensure_ascii=False,separators=(',',':')))
    return f"give @s minecraft:{base}[custom_model_data={cmd},custom_data={{stillwing:{{{payload}}}}},custom_name={text}{extra}] 1"
def setv(key,n,target='@s'):return f'scoreboard players set {target} {O}{key} {n}'
def add(key,n,target='@s'):return f'scoreboard players add {target} {O}{key} {n}'
def sub(key,n,target='@s'):return f'scoreboard players remove {target} {O}{key} {n}'
def op(lhs,k,operator,rhs,j):return f'scoreboard players operation {lhs} {O}{k} {operator} {rhs} {O}{j}'
def time(key='now',target='#global'):return 'execute store result score '+target+' '+O+key+' run time query gametime'
def success(cmd):return 'execute store success score @s owze_ok run '+cmd
def status(slot):return f'execute unless items entity @s {slot} * run '+setv('ok',1)
def build(nodes):
    FUNCTIONS.clear()
    keys='id lvl dur xp swing owner lock last due hits now delta q ok count'.split()
    fn('load',*[f'scoreboard objectives add {O+k} dummy' for k in keys], 'scoreboard objectives add owze_work trigger',add('id',0,'#next'))
    fn('tick',time(),f'execute {READY} in minecraft:overworld run '+call('install'),f'execute {READY} in minecraft:overworld as @e[type=minecraft:interaction,tag=owze.tree] at @s run '+call('node_tick'),
       f'execute {READY} as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s if dimension minecraft:overworld run '+call('player_tick'))
    fn('player_tick','scoreboard players enable @s owze_work',
       'execute if score @s owze_swing matches 1.. run '+sub('swing',1),
       f'execute if entity @s[{SHOP}] if score @s owze_work matches 1 run '+call('starter'),
       f'execute if entity @s[{SHOP}] if score @s owze_work matches 2 run '+call('craft'),
       f'execute if entity @s[{SHOP}] if score @s owze_work matches 3 run '+call('repair'),
       f'execute if entity @s[{SHOP}] if score @s owze_work matches 4 run '+call('menu'),
       f'execute if entity @s[{SHOP}] if score @s owze_work matches 5 run '+call('fine_kit'),
       'scoreboard players set @s owze_work 0')
    free=[status(f'hotbar.{i}') for i in range(9)]+[status(f'inventory.{i}') for i in range(27)]
    fn('space',setv('ok',0),*free,'return run scoreboard players get @s owze_ok')
    fn('menu',tell("Keeper's Store · /trigger owze_work set 1 (first axe), 2 (make repair kit), 3 (repair axe in hand), 5 (fine kit: two Q3 timber)."))
    fn('starter', 'execute if entity @s[tag=owze.issued] run return run '+tell('The starter axe has already been issued.'),
       guard('function '+N+':space','Make room in your inventory.'),
       success(give('wooden_axe',423210,'tool:1b','Stillwing Hand Axe',',unbreakable={}')),
       guard('score @s owze_ok matches 1','The axe could not be delivered.'),
       'tag @s add owze.issued',add('id',1,'#next'),op('@s','id','=','#next','id'),setv('lvl',1),setv('dur',12),setv('xp',0),setv('swing',0),
       tell('Use the axe on marked Frostpine outside the sanctuary. 12 working blows.'))
    fn('node_tick',f'execute if score @s owze_due <= #global owze_now if score @s owze_due matches 1.. run '+call('ready'),
       'execute if score @s owze_lock <= #global owze_now if score @s owze_owner matches 1.. run '+call('release'),
       'execute if data entity @s attack on attacker if entity '+PLAYER+' run '+call('hit'),
       'data remove entity @s attack',
       'execute if score @s owze_owner matches 1.. run '+call('timing'))
    fn('ready',setv('due',0),call('release'))
    fn('release',setv('owner',0),setv('lock',0),setv('hits',0),setv('q',1),setv('last',0))
    fn('hit',
       f'execute unless entity @s[distance=..4.5] run return 0',
       f'execute unless items entity @s weapon.mainhand {AXE} run return 0',
       'execute unless score @s owze_lvl matches 1.. run return 0',
       'execute unless score @s owze_dur matches 1.. run return run '+tell('Your axe needs repair at Stillwing.'),
       'execute unless score @s owze_swing matches 0 run return 0',
       f'execute if score {NODE} owze_due matches 1.. run return run '+tell('Frostpine exhausted.'),
       # Check ownership before paying durability. Credentials survive leaving/rejoining.
       f'execute if score {NODE} owze_owner matches 1.. unless score {NODE} owze_owner = @s owze_id run return run '+tell('That Frostpine is reserved.'),
       guard('score @s owze_id matches 1..','Obtain a starter axe at Stillwing.'),
       # Require a free output slot on the final hit; no loose timber spills to the ground.
       f'execute if score {NODE} owze_hits matches 2 unless function {N}:space run return run '+tell('Make room for timber.'),
       op(NODE,'owner','=','@s','id'),
       op(NODE,'lock','=','#global','now'),add('lock',100,NODE),
       setv('swing',6),
       op('@s','delta','=','#global','now'),op('@s','delta','-=',NODE,'last'),
       f'execute if score {NODE} owze_hits matches 1.. if score @s owze_delta matches 8..14 run '+add('q',1,NODE),
       op(NODE,'last','=','#global','now'),add('hits',1,NODE),sub('dur',1),
       f'execute if score {NODE} owze_hits matches 3 run '+call('harvest'))
    fn('harvest',
       *[f'execute if score {NODE} owze_q matches {q} run '+give('stick',423211,f'timber:1b,quality:{q}',f'Frostpine Timber · Q{q}') for q in (1,2,3)],
       op(NODE,'due','=','#global','now'),add('due',600,NODE),f'execute as {NODE} run '+call('release'),
       add('xp',1),'execute if score @s owze_xp matches 3.. run '+setv('lvl',2),tell('Frostpine harvested.'))
    fn('craft',f'execute store result score @s owze_count run clear @s {WOOD} 0',
       guard('score @s owze_count matches 2..','Need two Frostpine Timber (any quality).'),
       guard(f'function {N}:space','Make room for the repair kit.'),success(give('paper',423212,'kit:1b','Stillwing Repair Kit',',max_stack_size=1')),
       guard('score @s owze_ok matches 1','The kit could not be delivered.'),f'clear @s {WOOD} 2',tell('Repair kit crafted. Keep it for your return.'))
    q3='minecraft:stick[custom_data~{stillwing:{timber:1b,quality:3}}]'
    fn('fine_kit',f'execute store result score @s owze_count run clear @s {q3} 0',
       guard('score @s owze_count matches 2..','Need two Q3 Frostpine Timber.'),
       guard(f'function {N}:space','Make room for the fine kit.'),
       success(give('paper',423212,'kit:1b,fine:1b','Stillwing Repair Kit Fine',',max_stack_size=1')),
       guard('score @s owze_ok matches 1','The kit could not be delivered.'),f'clear @s {q3} 2',
       tell('Fine repair kit crafted.'))
    fn('repair',guard(f'items entity @s weapon.mainhand {AXE}','Hold your Stillwing Hand Axe.'),
       guard('score @s owze_lvl matches 1..','Obtain your starter axe first.'),
       guard('score @s owze_dur matches ..11','The axe needs no repair.'),
       f'execute store result score @s owze_count run clear @s {KIT} 0',
       guard('score @s owze_count matches 1..','Need one Stillwing Repair Kit.'),
       f'execute store result score @s owze_q run clear @s {FINE} 0',
       f'execute if score @s owze_q matches 1.. run clear @s {FINE} 1',
       f'execute if score @s owze_q matches 0 run clear @s {KIT} 1',
       'execute if score @s owze_q matches 1.. run '+setv('dur',12),
       'execute if score @s owze_q matches 0 run '+add('dur',9),
       'execute if score @s owze_dur matches 13.. run '+setv('dur',12),
       tell('Axe repaired. Fine kits restore all twelve uses.'))
    # A lightweight, durable overlay; no harvested terrain block is changed.
    fn('visual',f'execute {READY} in minecraft:overworld as @e[type=minecraft:interaction,tag=owze.tree] at @s run '+call('node_visual'),'schedule function '+N+':visual 10t replace')
    FUNCTIONS['load']+='schedule function '+N+':visual 10t replace\n'
    fn('node_visual',
       'execute if score @s owze_due matches 0 unless score @s owze_owner matches 1.. run particle minecraft:happy_villager ~ ~0.45 ~ .15 .2 .15 0 2 normal @a[distance=..18]',
       'execute if score @s owze_due matches 1.. run particle minecraft:smoke ~ ~0.3 ~ .15 .08 .15 0 2 normal @a[distance=..18]')
    fn('timing',op('@s','delta','=','#global','now'),op('@s','delta','-=','@s','last'),
       'execute if score @s owze_owner matches 1.. if score @s owze_delta matches 7..12 run particle minecraft:happy_villager ~ ~0.7 ~ .12 .18 .12 0 3 normal @a[distance=..18]')
    commands=[]
    for i,(x,y,z) in enumerate(nodes):
        loc=f'{x+.9:g} {y:g} {z+.5:g}'; tag=f'owze.tree{i}'
        commands.extend([f'execute positioned {loc} if loaded ~ ~ ~ if entity @a[distance=..22,gamemode=adventure,scores={{owz_realm=1}}] if block ~1 ~ ~ minecraft:spruce_log unless entity @e[type=minecraft:interaction,tag={tag},distance=..0.2] run summon minecraft:interaction ~ ~ ~ {{width:0.8f,height:1.35f,response:1b,Tags:["owze.tree","{tag}"]}}',
            f'execute positioned {loc} as @e[type=minecraft:interaction,tag={tag},distance=..0.2] unless score @s owze_due matches 0.. run '+call('initialize')])
    fn('install',f'execute unless score #build owz_state matches 2 run return run '+tell('Stillwing geometry is not ready.'),*commands)
    fn('initialize',setv('due',0),call('release'))
    return FUNCTIONS

def main():
    p=argparse.ArgumentParser()
    p.add_argument('manifest',type=Path)
    p.add_argument('target',type=Path)
    args=p.parse_args()
    config=json.loads(args.manifest.read_text())
    nodes=[tuple(row['feet']) for row in config['nodes']]
    if config['schema']!='stillwing-frostpine-geometry/1' or not config['geometry_verified'] or len(set(nodes))!=len(nodes) or len(nodes)!=3:
        p.error('Supply three unique terrain-verified Frostpine node positions.')
    if any(row.get('target_spruce') != [x+1,y,z] for row,(x,y,z) in zip(config['nodes'],nodes)):
        p.error('Each interaction must face the documented east-adjacent Frostpine trunk.')
    if any(not all(type(v) is int for v in a) or not (0<=a[0]<320 and 256<=a[2]<432 and -64<=a[1]<=310) for a in nodes):
        p.error('Frostpine belongs to the exterior Articuno slice, never inside the sanctuary.')
    with ZipFile(args.target,'w',ZIP_DEFLATED) as pack:
        def write(name, value):
            pack.writestr(ZipInfo(name, (2026, 1, 1, 0, 0, 0)), value, ZIP_DEFLATED, compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Stillwing · Frostpine and repair vertical slice'}}))
        for tag in ('load','tick'):
            write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{N}:{tag}']}))
        for k,v in sorted(build(nodes).items()):write(f'data/{N}/function/{k}.mcfunction',v)
        write('origins-frostpine-geometry.json',json.dumps(config,sort_keys=True))
if __name__=='__main__':main()
