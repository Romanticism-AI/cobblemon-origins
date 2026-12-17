"""Generate opt-in 1.21.1 Whiteout Roost addon; no Cobblemon write bridge."""
import argparse
import json
from pathlib import Path
from whiteout_roost import ENTRY,FACE,ACTORS,POCKETS,worldpoint

def build(root,entry=ENTRY,face=FACE):
    ns='origins_roost:'
    def put(path,s):
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s+'\n')
    def js(path,v):put(path,json.dumps(v,indent=2))
    def fn(name,s):put('data/origins_roost/function/'+name+'.mcfunction',s)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Whiteout Roost party trial'}})
    for n in ('load','tick'):js(f'data/minecraft/tags/function/{n}.json',{'values':[ns+n]})
    fn('load','''scoreboard objectives add owzr_trial dummy
scoreboard objectives add owzr_role dummy
scoreboard objectives add owzr_clear dummy
execute unless score #stage owzr_trial matches 0..4 run scoreboard players set #stage owzr_trial 0''')
    coords={**ACTORS,'lookout':(6,1,18),**{f'pocket{i}':p for i,p in enumerate(POCKETS)}}
    guard='if score #build owz_state matches 2'
    x,y,z=entry
    fn('tick',f'execute in minecraft:overworld positioned {x} {y} {z} {guard} if entity @a[distance=..57,scores={{owz_realm=1}}] run function {ns}active')
    corners=[worldpoint(entry,face,(u,v,d)) for u in (-16,16) for v in (0,10) for d in (19,45)]
    lo=tuple(min(k[i] for k in corners) for i in range(3))
    hi=tuple(max(k[i] for k in corners) for i in range(3))
    box=','.join(f'{k}={n}' for k,n in zip(('x','y','z','dx','dy','dz'),(*lo,*(b-a for a,b in zip(lo,hi)))))
    holder=f'@a[{box},scores={{owz_realm=1,owzr_role=1}},limit=1]'
    carrier=f'@a[{box},scores={{owz_realm=1,owzr_role=2}},limit=1]'
    spawn=[]
    for n,p in coords.items():
        a,b,c=worldpoint(entry,face,p);tag='owzr_'+n
        spawn.append(f'execute positioned {a+.5} {b} {c+.5} unless entity @e[type=interaction,tag={tag},distance=..1] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.25f,height:1.8f,response:1b}}')
        mat={'egg':'sniffer_egg','guardian':'blue_ice','holder':'cut_copper','carrier':'oxidized_copper'}.get(n,'amethyst_block')
        spawn.append(f'execute positioned {a+.5} {b} {c+.5} unless entity @e[type=block_display,tag={tag}_v,distance=..1] run summon block_display ~-0.5 ~ ~-0.5 {{Tags:["{tag}_v"],block_state:{{Name:"minecraft:{mat}"}}}}')
        js('data/origins_roost/advancement/'+n+'.json',{'criteria':{'touch':{'trigger':'minecraft:player_hurt_entity' if n=='guardian' else 'minecraft:player_interacted_with_entity','conditions':{'entity':{'nbt':'{Tags:["'+tag+'"]}','type':'minecraft:interaction'}}}},'rewards':{'function':ns+n}})
        fn(n,f'advancement revoke @s only {ns}{n}\nexecute at @s if dimension minecraft:overworld positioned {a+.5} {b} {c+.5} {guard} if entity @s[distance=..2.6,scores={{owz_realm=1}}] run function {ns}event/{n}')
    fn('active','\n'.join([
        f'execute as @a[scores={{owzr_role=1..2}}] at @s unless dimension minecraft:overworld run scoreboard players set @s owzr_role 0',
        f'execute as @a[scores={{owzr_role=1..2}}] unless entity @s[{box},scores={{owz_realm=1}}] run scoreboard players set @s owzr_role 0',
        f'execute unless entity {holder} run scoreboard players set #stage owzr_trial 0',
        f'execute unless entity {carrier} run scoreboard players set #stage owzr_trial 0',
        *spawn]))
    for n,role,selector,message in (
        ('holder',1,holder,'Sostén el soporte aquí mientras la otra persona lleva la luz.'),
        ('carrier',2,carrier,'Empieza en el refugio izquierdo, sigue al derecho y vuelve a la cornisa izquierda.')):
        fn('event/'+n,f'execute unless score @s owzr_role matches 1..2 unless entity {selector} run function {ns}join/{n}')
        fn('join/'+n,f'scoreboard players set @s owzr_role {role}\ntitle @s actionbar '+json.dumps({'text':message},ensure_ascii=False))
    a,b,c=worldpoint(entry,face,ACTORS['holder'])
    hold=f'@a[x={a+.5},y={b},z={c+.5},distance=..2.5,scores={{owz_realm=1,owzr_role=1}},limit=1]'
    for i in range(3):
        fn(f'event/pocket{i}',f'''execute unless entity {hold} run title @s actionbar {{"text":"Alguien debe sostener el soporte del ancla.","color":"yellow"}}
execute if score @s owzr_role matches 2 if entity {hold} if score #stage owzr_trial matches {i} run function {ns}step/{i}''')
        fn(f'step/{i}',f'''scoreboard players add #stage owzr_trial 1
playsound minecraft:block.amethyst_block.chime ambient @s ~ ~ ~ 1 1
title @s actionbar {{"text":"Refugio {i+1}/3 encendido","color":"aqua"}}''')
    fn('event/lookout','title @s actionbar {"text":"Mirador: sigue la cornisa derecha para observar el huevo. Para encender los refugios, ven con otra persona.","color":"aqua"}')
    fn('event/guardian',f'''execute unless score #stage owzr_trial matches 3 run title @s actionbar {{"text":"Enciende los tres refugios para exponer el eco de Rimeclaw.","color":"yellow"}}
execute if score @s owzr_role matches 2 if entity {hold} if score #stage owzr_trial matches 3 run function {ns}expose''')
    fn('expose','''scoreboard players set #stage owzr_trial 4
playsound minecraft:block.glass.break hostile @s ~ ~ ~ 1 0.8
title @s actionbar {"text":"Eco de Rimeclaw disipado. Ve al huevo sin abandonar el soporte.","color":"aqua"}''')
    fn('event/egg',f'''execute unless score #stage owzr_trial matches 4 run title @s actionbar {{"text":"Huevo en hibernación. Recorre el mirador; el rito necesita dos personas y tres refugios.","color":"aqua"}}
execute if score @s owzr_role matches 2 if entity {hold} if score #stage owzr_trial matches 4 run function {ns}complete''')
    fn('complete',f'''scoreboard players set @s owzr_clear 1
scoreboard players set {hold} owzr_clear 1
title @s actionbar {{"text":"Rito de Whiteout Roost completado","color":"green"}}
title {hold} actionbar {{"text":"Rito de Whiteout Roost completado","color":"green"}}
scoreboard players set #stage owzr_trial 0
scoreboard players set {hold} owzr_role 0
scoreboard players set @s owzr_role 0''')
    # No faction authority or combat flag is written by an independent ritual.

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path);p.add_argument('--entry',nargs=3,type=int,default=ENTRY)
    p.add_argument('--face',choices=('north','east','south','west'),default=FACE)
    a=p.parse_args();build(a.output,tuple(a.entry),a.face)
