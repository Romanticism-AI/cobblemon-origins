"""Opt-in native diversion proof of gameplay, 1.21.1."""
import argparse
import json
from pathlib import Path
from reedglass_sluice import map_point,POINTS

# Moltres can reuse ordered inspection/event primitives, not Zapdos ecology
# or coordinates: read fracture → clear sightline → tag cool seam → report.
ORDER=['intake','inspection','relief','tailrace']
MESSAGES=[
    'La toma alimenta un canal secundario. Revisa el nivel por el borde izquierdo.',
    'Nivel comprobado. Cruza por el puente y sube al alivio del lado derecho.',
    'Derivación comprobada. Baja al canal de salida; no cruces nadando.',
    'Mantención de Reedglass Sluice confirmada. Sal por la galería o vuelve a pie.',
]
MOLTRES_PHASE_PLAN=('fracture_survey','lookout','cool_seam','field_report')

def build(root,entry,face,fixture=True):
    ns='origins_reedglass:'
    def put(path,value):
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(value+'\n')
    def js(path,value):put(path,json.dumps(value,ensure_ascii=False,indent=2))
    def fn(name,s):put('data/origins_reedglass/function/'+name+'.mcfunction',s)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Reedglass Sluice opt-in'}})
    for n in ('load','tick'):
        js(f'data/minecraft/tags/function/{n}.json',{'values':[] if fixture else [ns+n]})
    fn('load','scoreboard objectives add orsg_flow dummy')
    x,y,z=entry
    guard='if score #build owz_state matches 2'
    fn('tick',f'execute in minecraft:overworld positioned {x} {y} {z} {guard} if entity @a[scores={{owz_realm=2}},distance=..53] run function {ns}anchors')
    spawn=[]
    for i,n in enumerate(ORDER):
        a,b,c=map_point(entry,face,POINTS[n]);tag='orsg_'+n
        spawn.append(f'execute positioned {a+.5} {b} {c+.5} unless entity @e[type=interaction,tag={tag},distance=..1] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.1f,height:2.0f,response:1b}}')
        spawn.append(f'execute positioned {a+.5} {b} {c+.5} unless entity @e[type=block_display,tag={tag}_v,distance=..1] run summon block_display ~-0.5 ~ ~-0.5 {{Tags:["{tag}_v"],block_state:{{Name:"minecraft:lightning_rod"}}}}')
        js('data/origins_reedglass/advancement/'+n+'.json',{'criteria':{'use':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':{'nbt':'{Tags:["'+tag+'"]}','type':'minecraft:interaction'}}}},'rewards':{'function':ns+n}})
        stage='unless score @s orsg_flow matches 1..' if i==0 else f'if score @s orsg_flow matches {i}'
        fn(n,f'advancement revoke @s only {ns}{n}\nexecute at @s if dimension minecraft:overworld positioned {a+.5} {b} {c+.5} {guard} if entity @s[distance=..2.9,scores={{owz_realm=2}}] {stage} run function {ns}event/{n}')
        fn('event/'+n,f'''scoreboard players set @s orsg_flow {i+1}
playsound minecraft:block.copper_bulb.turn_on block @s ~ ~ ~ 1 0.8
title @s actionbar {json.dumps({'text':MESSAGES[i],'color':'aqua'},ensure_ascii=False)}''')
    fn('anchors','\n'.join(spawn))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path)
    p.add_argument('--entry',nargs=3,type=int,required=True)
    p.add_argument('--face',required=True,choices=('north','east','south','west'))
    p.add_argument('--active-for-reviewed-lab',action='store_true',
        help='enable tick/load hooks only after verifying the composed geometry and assigned realm offset')
    a=p.parse_args();build(a.output,tuple(a.entry),a.face,not a.active_for_reviewed_lab)
