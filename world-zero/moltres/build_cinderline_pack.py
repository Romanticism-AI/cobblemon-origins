"""Generate an opt-in 1.21.1 Cinderline inspection addon; inert by default."""
import argparse
import json
from pathlib import Path
from cinderline_quarry import ENTRY,POINTS

EVIDENCE=('fracture','vent_sightline','cold_seam')
LABELS={'fracture':'Fractura: el desprendimiento quedó bajo la viga rota.',
    'vent_sightline':'Ventilación: el conducto alto comunica con el cielo.',
    'cold_seam':'Veta: la costra clara marca un frente frío y estable en este ensayo.'}

class Survey:
    def __init__(self):
        self.evidence=set();self.confirmed=False
    def inspect(self,station):
        if station in EVIDENCE:
            self.evidence.add(station)
            return 'recorded'
        if station=='survey_desk' and len(self.evidence)==3:
            self.confirmed=True
            return 'confirmed'
        return 'no-change'

def build(root,entry,fixture=True):
    ns='origins_cinderline:'
    def put(path,s):
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s+'\n')
    def js(path,o):put(path,json.dumps(o,ensure_ascii=False,indent=2))
    def fn(name,s):put('data/origins_cinderline/function/'+name+'.mcfunction',s)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Cinderline Quarry optional inspection'}})
    for n in ('load','tick'):
        js(f'data/minecraft/tags/function/{n}.json',{'values':[] if fixture else [ns+n]})
    objectives={k:'ocq_s'+str(i) for i,k in enumerate(EVIDENCE)}
    fn('load','\n'.join(f'scoreboard objectives add {o} dummy' for o in (*objectives.values(),'ocq_done')))
    x,y,z=entry; ox,oy,oz=(a-b for a,b in zip(entry,ENTRY))
    guard='if score #build owz_state matches 2'
    fn('tick',f'execute in minecraft:overworld positioned {x} {y} {z} {guard} if entity @a[distance=..49,scores={{owz_realm=3}}] run function {ns}anchors')
    lines=[]
    for station,(a,b,c) in POINTS.items():
        a,b,c=a+ox+.5,b+oy,c+oz+.5
        tag='ocq_'+station
        lines.append(f'execute positioned {a} {b} {c} unless entity @e[type=interaction,tag={tag},distance=..1] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.1f,height:1.8f,response:1b}}')
        lines.append(f'execute positioned {a} {b} {c} unless entity @e[type=block_display,tag={tag}_v,distance=..1] run summon block_display ~-0.5 ~ ~-0.5 {{Tags:["{tag}_v"],block_state:{{Name:"minecraft:polished_blackstone"}}}}')
        js('data/origins_cinderline/advancement/'+station+'.json',{'criteria':{'use':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},'rewards':{'function':ns+station}})
        fn(station,f'advancement revoke @s only {ns}{station}\nexecute at @s if dimension minecraft:overworld positioned {a} {b} {c} {guard} if entity @s[distance=..2.9,scores={{owz_realm=3}}] run function {ns}event/{station}')
        if station in objectives:
            fn('event/'+station,f'scoreboard players set @s {objectives[station]} 1\nplaysound minecraft:block.copper_bulb.turn_on block @s ~ ~ ~ 1 0.8\ntitle @s actionbar '+json.dumps({'text':LABELS[station],'color':'gold'},ensure_ascii=False))
    fn('anchors','\n'.join(lines))
    proof=' '.join(f'if score @s {o} matches 1' for o in objectives.values())
    fn('event/survey_desk',f'''execute {proof} run scoreboard players set @s ocq_done 1
execute if score @s ocq_done matches 1 run title @s actionbar {{"text":"Informe confirmado. Regresa por la entrada, sin recompensa de ensayo.","color":"green"}}
execute unless score @s ocq_done matches 1 run title @s actionbar {{"text":"Inspecciona la fractura, la ventilación y la veta fría. El orden es libre.","color":"yellow"}}''')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--entry',nargs=3,type=int,required=True,help='absolute reviewed Overworld anchor')
    p.add_argument('--active-for-reviewed-lab',action='store_true')
    a=p.parse_args();build(a.output,tuple(a.entry),not a.active_for_reviewed_lab)
