"""Opt-in Ashen Crown native two-route rendezvous; no active Cobblemon integration."""
import argparse
import json
from pathlib import Path
from ashen_crown import STATIONS

class Rendezvous:
    def __init__(self):
        self.records={};self.briefed=set();self.ready={};self.completions=set()
    def record(self,player,side):
        if side not in (1,2) or player in self.completions:return False
        success=self.records.setdefault(player,side)==side
        return success
    def hear(self,player):
        if player in self.records:self.briefed.add(player)
    def confirm(self,player,nearby,tick):
        if player not in self.briefed or player in self.completions:return False
        self.ready[player]=tick+100
        for other in nearby:
            if (other!=player and self.ready.get(other,-1)>=tick and other not in self.completions
                    and self.records.get(other) in (1,2) and self.records[other]!=self.records[player]):
                self.completions.update((player,other));return True
        return False

def build(root,lookout,enabled=False):
    ns='origins_ashencrown:'
    def put(p,s):
        f=root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s+'\n')
    def js(p,o):put(p,json.dumps(o,ensure_ascii=False,indent=2))
    def fn(p,s):put('data/origins_ashencrown/function/'+p+'.mcfunction',s)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Ashen Crown rendezvous trial'}})
    for n in ('load','tick'):
        js(f'data/minecraft/tags/function/{n}.json',{'values':[ns+n] if enabled else []})
    fields=('side','brief','ready','clear')
    fn('load','\n'.join(f'scoreboard objectives add oac_{n} dummy' for n in fields))
    guard='if score #build owz_state matches 2'
    x,y,z=lookout;ox,oy,oz=(a-b for a,b in zip(lookout,STATIONS['lookout']))
    fn('tick',f'''scoreboard players remove @a[scores={{oac_ready=1..}}] oac_ready 1
execute in minecraft:overworld positioned {x} {y} {z} {guard} if entity @a[distance=..63,scores={{owz_realm=3}}] run function {ns}anchors''')
    mats={'lookout':'tuff_bricks','west_record':'cut_copper','east_record':'oxidized_copper',
          'guardian_echo':'basalt','egg':'sniffer_egg'}
    lines=[]
    for n,(a,b,c) in STATIONS.items():
        a,b,c=a+ox+.5,b+oy,c+oz+.5;tag='oac_'+n
        lines.extend([
            f'execute positioned {a} {b} {c} unless entity @e[type=interaction,tag={tag},distance=..1] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.1f,height:1.8f,response:1b}}',
            f'execute positioned {a} {b} {c} unless entity @e[type=block_display,tag={tag}_v,distance=..1] run summon block_display ~-0.5 ~ ~-0.5 {{Tags:["{tag}_v"],block_state:{{Name:"minecraft:{mats[n]}"}}}}'])
        js('data/origins_ashencrown/advancement/'+n+'.json',{'criteria':{'touch':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},'rewards':{'function':ns+n}})
        fn(n,f'advancement revoke @s only {ns}{n}\nexecute at @s if dimension minecraft:overworld positioned {a} {b} {c} {guard} if entity @s[distance=..2.9,scores={{owz_realm=3}}] run function {ns}event/{n}')
    fn('anchors','\n'.join(lines))
    fn('event/lookout','title @s actionbar {"text":"Mirador: ambas cornisas llegan al huevo. En solitario puedes observar y volver por cualquier lado.","color":"gold"}')
    for n,side in [('west_record',1),('east_record',2)]:
        fn('event/'+n,f'''execute unless score @s oac_clear matches 1.. unless score @s oac_side matches 1..2 run scoreboard players set @s oac_side {side}
execute if score @s oac_side matches {side} run title @s actionbar {{"text":"Registro conservado. Encuentra a alguien que haya recorrido la otra cornisa.","color":"gold"}}
execute unless score @s oac_side matches {side} run title @s actionbar {{"text":"Ya elegiste el registro del otro lado.","color":"yellow"}}''')
    fn('event/guardian_echo','''execute if score @s oac_side matches 1..2 run scoreboard players set @s oac_brief 1
title @s actionbar {"text":"Calderhorn: eco narrativo del guardián. No hay combate activo.","color":"gold"}''')
    fn('event/egg',f'''execute if score @s oac_brief matches 1 if score @s oac_side matches 1..2 unless score @s oac_clear matches 1.. run function {ns}ready
execute unless score @s oac_brief matches 1 run title @s actionbar {{"text":"El huevo duerme. Para registrar el rito, sigue una cornisa, habla con el eco y reúnete con otra persona.","color":"gold"}}''')
    selectors={n:f'@a[distance=..2.9,scores={{owz_realm=3,oac_side={n},oac_brief=1,oac_ready=1..}},sort=nearest,limit=1]' for n in (1,2)}
    fn('ready','\n'.join([
      'scoreboard players set @s oac_ready 100',
      'title @s actionbar {"text":"Confirmación lista. La otra persona debe confirmar junto al huevo.","color":"yellow"}',
      *[f'execute if score @s oac_side matches {n} if entity {selectors[3-n]} run function {ns}pair/{n}' for n in (1,2)]]))
    for n in (1,2):
        q=selectors[3-n]
        # Set persistent confirmations before consuming the transient marker.
        fn(f'pair/{n}',f'''scoreboard players set @s oac_clear 1
scoreboard players set {q} oac_clear 1
title @s actionbar {{"text":"Rito de Ashen Crown registrado","color":"green"}}
title {q} actionbar {{"text":"Rito de Ashen Crown registrado","color":"green"}}
scoreboard players set {q} oac_ready 0
scoreboard players set @s oac_ready 0''')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path)
    p.add_argument('--lookout',nargs=3,type=int,required=True)
    p.add_argument('--active-for-reviewed-lab',action='store_true')
    a=p.parse_args();build(a.output,tuple(a.lookout),a.active_for_reviewed_lab)
