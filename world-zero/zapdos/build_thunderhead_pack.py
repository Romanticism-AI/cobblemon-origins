"""Compile a dormant Thunderhead inspection fixture at an explicitly reviewed offset."""
from argparse import ArgumentParser
import json
from pathlib import Path

from thunderhead_array import ANCHORS, ENTRY, NAME

NS='origins_thunderhead'


def build(output, absolute_entry, *, active_for_reviewed_lab=False):
    delta=(absolute_entry[0]-ENTRY[0],absolute_entry[2]-ENTRY[2])
    if absolute_entry[1]!=ENTRY[1] or any(v%16 for v in delta):
        raise ValueError('Thunderhead candidate needs a matching Y and chunk-aligned X/Z offset')
    output.mkdir(parents=True,exist_ok=False)
    def write(name,data):
        p=output/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(data,encoding='utf-8')
    def f(key,*lines):
        write(f'data/{NS}/function/{key}.mcfunction','\n'.join(lines)+'\n')
    def chat(text):
        return 'tellraw @s '+json.dumps({'text':text,'color':'aqua'},ensure_ascii=False)
    write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':NAME+' • dormant private inspection'}}))
    for key in ('load','tick'):
        write(f'data/minecraft/tags/function/{key}.json',json.dumps({'values':[NS+':'+key] if active_for_reviewed_lab else []}))
    f('load',*[f'scoreboard objectives add otha_{state} dummy' for state in ('vane','sill','echo','sealed')])
    x,y,z=absolute_entry
    f('tick','execute unless score #build owz_state matches 2 run return 0',
      f'execute in minecraft:overworld positioned {x} {y} {z} if entity @a[distance=..64,gamemode=adventure,scores={{owz_realm=2}}] run function {NS}:anchors')
    summon=[]
    for key,(_,p) in ANCHORS.items():
        a,b,c=p[0]+delta[0],p[1],p[2]+delta[1]
        tag=f'otha.{key}'
        summon.append(f'execute positioned {a+.5:g} {b} {c+.5:g} if loaded ~ ~ ~ unless entity @e[type=minecraft:interaction,tag={tag},distance=..1] run summon minecraft:interaction ~ ~ ~ {{Tags:["{tag}"],width:1.0f,height:1.8f,response:1b}}')
        write(f'data/{NS}/advancement/{key}.json',json.dumps({'criteria':{'use':{'trigger':'minecraft:player_interacted_with_entity',
            'conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},
            'rewards':{'function':NS+':approach/'+key}}))
        f('approach/'+key,f'advancement revoke @s only {NS}:{key}',
          f'execute at @s if dimension minecraft:overworld positioned {a+.5:g} {b} {c+.5:g} if entity @s[gamemode=adventure,distance=..3,scores={{owz_realm=2}}] if score #build owz_state matches 2 run function {NS}:record/{key}')
    f('anchors',*summon)
    f('record/chart',chat('Lee la dirección de la veleta y contrástala con el refugio del lado opuesto. Puedes inspeccionarlos en cualquier orden.'))
    f('record/vane','scoreboard players set @s otha_vane 1',chat('Downwind Vane: entrada registrada.'))
    f('record/sill','scoreboard players set @s otha_sill 1',chat('Shelter Sill: entrada registrada.'))
    f('record/echo','execute unless score @s otha_vane matches 1 run return run '+chat('Primero registra Downwind Vane.'),
      'execute unless score @s otha_sill matches 1 run return run '+chat('Primero registra Shelter Sill.'),
      'scoreboard players set @s otha_echo 1',chat('Array Echo: prueba individual registrada. El guardián no está activo en esta versión.'))
    f('record/record','execute if score @s otha_sealed matches 1 run return run '+chat('Informe ya registrado.'),
      'execute unless score @s otha_echo matches 1 run return run '+chat('La lectura de Array Echo aún no está completa.'),
      'scoreboard players set @s otha_sealed 1',chat('Informe confirmado. Vuelve por la galería; no se aplica recompensa de facción.'))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--entry',required=True,nargs=3,type=int)
    p.add_argument('--active-for-reviewed-lab',action='store_true')
    a=p.parse_args()
    build(a.output,a.entry,active_for_reviewed_lab=a.active_for_reviewed_lab)
