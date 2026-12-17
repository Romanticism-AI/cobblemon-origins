"""Opt-in native Fulgar trial. Coordinates must be explicitly reviewed."""
import argparse
import json
from pathlib import Path
from fulgar_runworks import ENTRY,BANKS,VERIFY,HINTS,point

def build(root,entry,enabled=False):
    ns='origins_fulgar:'
    def put(p,s):
        f=root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s+'\n')
    def js(p,o):put(p,json.dumps(o,ensure_ascii=False,indent=2))
    def fn(p,s):put('data/origins_fulgar/function/'+p+'.mcfunction',s)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Fulgar Runworks optional personal grounding trial'}})
    for n in ('load','tick'):
        js(f'data/minecraft/tags/function/{n}.json',{'values':[ns+n] if enabled else []})
    fn('load','scoreboard objectives add ofgw_stage dummy\nscoreboard objectives add ofgw_done dummy')
    guard='if score #build owz_state matches 2'
    x,y,z=entry; dx,dy,dz=(a-b for a,b in zip(entry,ENTRY))
    fn('tick',f'execute in minecraft:overworld positioned {x} {y} {z} {guard} if entity @a[distance=..51,scores={{owz_realm=2}}] run function {ns}anchors')
    coords={n:(point(u,v,d),i,n==correct) for i,(_,correct,p) in enumerate(BANKS) for n,u,v,d in p}
    coords['verify']=(point(*VERIFY),3,False)
    spawn=[]
    for n,((a,b,c),stage,correct) in coords.items():
        a,b,c=a+dx+.5,b+dy,c+dz+.5;tag='ofgw_'+n
        mat='waxed_copper_block' if n in ('ridge','copper','bypass') else 'polished_basalt'
        spawn.extend([
            f'execute positioned {a} {b} {c} unless entity @e[type=interaction,tag={tag},distance=..1] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.1f,height:1.8f,response:1b}}',
            f'execute positioned {a} {b} {c} unless entity @e[type=block_display,tag={tag}_v,distance=..1] run summon block_display ~-0.5 ~ ~-0.5 {{Tags:["{tag}_v"],block_state:{{Name:"minecraft:{mat}"}}}}'])
        js('data/origins_fulgar/advancement/'+n+'.json',{'criteria':{'touch':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},'rewards':{'function':ns+n}})
        fn(n,f'advancement revoke @s only {ns}{n}\nexecute at @s if dimension minecraft:overworld positioned {a} {b} {c} {guard} if entity @s[distance=..2.8,scores={{owz_realm=2}}] run function {ns}event/{n}')
        if n=='verify':
            fn('event/'+n,'''execute if score @s ofgw_stage matches 3 run scoreboard players set @s ofgw_done 1
execute if score @s ofgw_done matches 1 run title @s actionbar {"text":"Retorno a tierra confirmado. La galería queda abierta.","color":"green"}
execute unless score @s ofgw_done matches 1 run title @s actionbar {"text":"Falta comprobar los tres bancos. Regresa por la franja clara.","color":"yellow"}''')
            continue
        message='Comprobado. Sigue la franja clara al siguiente banco.' if correct else HINTS[stage]
        check=f'if score @s ofgw_stage matches {stage}'
        line=json.dumps({'text':message,'color':'aqua' if correct else 'yellow'},ensure_ascii=False)
        actions=['execute unless score @s ofgw_stage matches 0.. run scoreboard players set @s ofgw_stage 0',
                 f'execute {check} run title @s actionbar {line}',
                 f'execute if score @s ofgw_stage matches ..{stage-1} run title @s actionbar {{"text":"Comprueba primero el banco anterior.","color":"yellow"}}' if stage else '# First bank']
        if correct:
            actions.append(f'execute {check} run playsound minecraft:block.amethyst_block.chime block @s ~ ~ ~ 1 1')
            actions.append(f'execute {check} run scoreboard players add @s ofgw_stage 1')
        fn('event/'+n,'\n'.join(actions))
    fn('anchors','\n'.join(spawn))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path)
    p.add_argument('--entry',nargs=3,type=int,required=True)
    p.add_argument('--active-for-reviewed-lab',action='store_true')
    a=p.parse_args();build(a.output,tuple(a.entry),a.active_for_reviewed_lab)
