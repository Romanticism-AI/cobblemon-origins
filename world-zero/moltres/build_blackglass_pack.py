"""Build the optional Blackglass Hoist local lab, inert by default."""
import argparse
import json
from pathlib import Path
from blackglass_hoist import ENTRY,CONTROLS,WEIGHTS,TARGET

class Balance:
    def __init__(self):
        self.weight=0;self.slots=0;self.confirmed=False
    def sample(self,name):
        if name not in WEIGHTS or self.slots>=2 or self.confirmed:return False
        self.weight+=WEIGHTS[name];self.slots+=1
        return True
    def weigh(self):
        if self.confirmed:return 'confirmed'
        if not self.slots:return 'empty'
        if self.slots==2 and self.weight==TARGET:self.confirmed=True
        self.weight=self.slots=0
        return 'confirmed' if self.confirmed else 'reset'

def build(root,entry,enabled=False):
    ns='origins_blackglass:'
    def put(path,text):
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text+'\n')
    def js(path,value):put(path,json.dumps(value,ensure_ascii=False,indent=2))
    def fn(n,text):put('data/origins_blackglass/function/'+n+'.mcfunction',text)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Blackglass Hoist optional personal trial'}})
    for n in ('load','tick'):
        js(f'data/minecraft/tags/function/{n}.json',{'values':[ns+n] if enabled else []})
    fn('load','\n'.join(f'scoreboard objectives add obh_{n} dummy' for n in ('mass','slots','done')))
    guard='if score #build owz_state matches 2'
    x,y,z=entry;ox,oy,oz=(a-b for a,b in zip(entry,ENTRY))
    fn('tick',f'execute in minecraft:overworld positioned {x} {y} {z} {guard} if entity @a[distance=..48,scores={{owz_realm=3}}] run function {ns}anchors')
    lines=[]
    mats={'scale':'lightning_rod','cinder':'terracotta','tuff':'tuff','glass':'obsidian'}
    for n,(a,b,c) in CONTROLS.items():
        a,b,c=a+ox+.5,b+oy,c+oz+.5
        tag='obh_'+n
        lines.extend([f'execute positioned {a} {b} {c} unless entity @e[type=interaction,tag={tag},distance=..1] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.2f,height:1.8f,response:1b}}',
        f'execute positioned {a} {b} {c} unless entity @e[type=block_display,tag={tag}_v,distance=..1] run summon block_display ~-0.5 ~ ~-0.5 {{Tags:["{tag}_v"],block_state:{{Name:"minecraft:{mats[n]}"}}}}'])
        js('data/origins_blackglass/advancement/'+n+'.json',{'criteria':{'sample':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},'rewards':{'function':ns+n}})
        fn(n,f'advancement revoke @s only {ns}{n}\nexecute at @s if dimension minecraft:overworld positioned {a} {b} {c} {guard} if entity @s[distance=..2.8,scores={{owz_realm=3}}] run function {ns}event/{n}')
        if n in WEIGHTS:
            fn('event/'+n,f'''execute unless score @s obh_done matches 1.. if score @s obh_slots matches 2.. run title @s actionbar {{"text":"Dos piezas cargadas; vuelve a la balanza.","color":"yellow"}}
execute unless score @s obh_done matches 1.. unless score @s obh_slots matches 2.. run function {ns}sample/{n}''')
            fn('sample/'+n,f'''scoreboard players add @s obh_mass {WEIGHTS[n]}
scoreboard players add @s obh_slots 1
playsound minecraft:block.stone.place block @s ~ ~ ~ 1 0.9
title @s actionbar {{"text":"Peso de la pieza: {WEIGHTS[n]}. Carga: ","extra":[{{"score":{{"name":"@s","objective":"obh_mass"}}}}]}}''')
    fn('anchors','\n'.join(lines))
    fn('event/scale',f'''execute if score @s obh_slots matches 2 if score @s obh_mass matches {TARGET} run scoreboard players set @s obh_done 1
execute if score @s obh_done matches 1 run title @s actionbar {{"text":"Contrapeso verificado. Desanda el recorrido.","color":"green"}}
execute unless score @s obh_done matches 1 run title @s actionbar {{"text":"Cesta vacía de nuevo. Busca dos piezas que sumen {TARGET}; puedes usar el mismo frente dos veces.","color":"yellow"}}
scoreboard players set @s obh_mass 0
scoreboard players set @s obh_slots 0''')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path)
    p.add_argument('--entry',nargs=3,type=int,required=True)
    p.add_argument('--active-for-reviewed-lab',action='store_true')
    a=p.parse_args();build(a.output,tuple(a.entry),a.active_for_reviewed_lab)
