"""Build an inactive-until-installed 1.21.1 relay addon for a chosen world anchor."""
import argparse
import json
from pathlib import Path
from iceglass_dungeon import architecture,PATTERNS

def pack(output,entry,face):
    points=architecture(lambda *_:None,lambda *_:0,entry,face)
    def write(path,content):
        p=output/path
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(content+'\n')
    def js(path,o):write(path,json.dumps(o,indent=2))
    def fn(path,s):write('data/origins_iceglass/function/'+path+'.mcfunction',s)
    namespace='origins_iceglass:'
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS Iceglass Relay'}})
    for name in ('load','tick'):
        js(f'data/minecraft/tags/function/{name}.json',{'values':[namespace+name]})
    fields=['stage','mask','paid','w0','w1','w2','w3']
    fn('load','\n'.join(f'scoreboard objectives add oire_{s} dummy' for s in fields))
    x,y,z=entry
    # Parent guard: only activate on established Articuno runtime.
    guard='if score #build owz_state matches 2'
    fn('tick',f'execute in minecraft:overworld positioned {x} {y} {z} {guard} if entity @a[distance=..52,scores={{owz_realm=1}}] run function {namespace}anchors')
    coords={**{f'wheel{i}':p for i,p in enumerate(points['wheels'])},
            'submit':points['submit'][0],'return':points['return'][0]}
    lines=[]
    for key,(a,b,c) in coords.items():
        a,c=a+0.5,c+0.5
        tag='oire_'+key
        lines.append(f'execute positioned {a} {b} {c} unless entity @e[type=interaction,tag={tag},distance=..1] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.1f,height:1.8f,response:1b}}')
        lines.append(f'execute positioned {a} {b} {c} unless entity @e[type=block_display,tag={tag}_v,distance=..1] run summon block_display ~-0.5 ~ ~-0.5 {{Tags:["{tag}_v"],block_state:{{Name:"minecraft:cut_copper"}}}}')
        js('data/origins_iceglass/advancement/'+key+'.json',{'criteria':{'use':{'trigger':'minecraft:player_interacted_with_entity',
            'conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},'rewards':{'function':namespace+key}})
        stageguard='if' if key=='return' else 'unless'
        fn(key,f'advancement revoke @s only {namespace}{key}\nexecute at @s if dimension minecraft:overworld positioned {a} {b} {c} {guard} if entity @s[distance=..3,scores={{owz_realm=1}}] {stageguard} score @s oire_stage matches 3.. run function {namespace}event/{key}')
    fn('anchors','\n'.join(lines))
    for i in range(4):
        bit=1<<i
        fn(f'event/wheel{i}',f'''execute unless score @s oire_w{i} matches 0..1 run scoreboard players set @s oire_w{i} 0
execute if score @s oire_w{i} matches 0 run scoreboard players add @s oire_mask {bit}
execute if score @s oire_w{i} matches 1 run scoreboard players remove @s oire_mask {bit}
scoreboard players add @s oire_w{i} 1
execute if score @s oire_w{i} matches 2 run scoreboard players set @s oire_w{i} 0
playsound minecraft:block.copper_bulb.turn_on block @s ~ ~ ~ 1 1
title @s actionbar {{"text":"Válvula {i+1}: " ,"extra":[{{"score":{{"name":"@s","objective":"oire_w{i}"}}}}]}}''')
    lines=['execute unless score @s oire_stage matches 0.. run scoreboard players set @s oire_stage 0',
           'execute unless score @s oire_mask matches 0..15 run scoreboard players set @s oire_mask 0']
    hints=['Abre 1; cierra 2, 3 y 4.','Abre 1 y 3; cierra 2 y 4.','Abre 2 y 4; cierra 1 y 3.']
    for stage in reversed(range(len(PATTERNS))):
        n=PATTERNS[stage]
        lines.append(f'execute if score @s oire_stage matches {stage} unless score @s oire_mask matches {n} run title @s actionbar {json.dumps({"text":hints[stage]},ensure_ascii=False)}')
        lines.append(f'execute if score @s oire_stage matches {stage} if score @s oire_mask matches {n} run function {namespace}balance')
    fn('event/submit','\n'.join(lines))
    fn('balance','\n'.join([
        'scoreboard players add @s oire_stage 1',
        *[f'scoreboard players set @s oire_{s} 0' for s in fields if s not in ('stage','paid')],
        'playsound minecraft:block.amethyst_block.chime block @s ~ ~ ~ 1 1',
        'title @s actionbar {"text":"Equilibrado. Comprueba el siguiente circuito.","color":"aqua"}',
        f'execute if score @s oire_stage matches 3.. unless score @s oire_paid matches 1.. run function {namespace}reward']))
    fn('reward','scoreboard players set @s oire_paid 1\nexperience add @s 45 points\ntitle @s actionbar {"text":"Iceglass Relay complete","color":"green"}')
    fn('event/return',f'tp @s {x+0.5} {y} {z+0.5}')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('x',type=int);p.add_argument('y',type=int);p.add_argument('z',type=int)
    p.add_argument('--face',default='south',choices=('north','east','south','west'))
    a=p.parse_args();pack(a.output,(a.x,a.y,a.z),a.face)
