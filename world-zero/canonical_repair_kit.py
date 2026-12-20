"""Existing two-Timber repair chain at the proved Stillwing court; off by default."""
import argparse
from itertools import combinations_with_replacement
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from canonical_arrival import REALMS, inputs
from profession_chains import CONSUME_ONE
from stillwing_economy import give

NS='origins_canonical_repair_kit'
O='owxk_'
AXE='minecraft:wooden_axe[custom_model_data=423210,custom_data~{stillwing:{tool:1b}}]'
KIT='minecraft:paper[custom_model_data=423212,custom_data={stillwing:{kit:1b}},max_stack_size=1]'
KIT_STACK=give('paper',423212,'kit:1b','Stillwing Repair Kit',',max_stack_size=1').removeprefix('give @s ').removesuffix(' 1')
TIMBER_STACK={q:give('stick',423211,f'timber:1b,quality:{q}',f'Frostpine Timber · Q{q}').removeprefix('give @s ').removesuffix(' 1') for q in (1,2,3)}
TIMBER={q:f'minecraft:stick[custom_model_data=423211,custom_data={{stillwing:{{timber:1b,quality:{q}}}}}]' for q in (1,2,3)}
SLOTS=tuple(f'{k}.{i}' for k,n in [('hotbar',9),('inventory',27)] for i in range(n))
PAIRS=tuple(combinations_with_replacement(TIMBER,2))


def build(site=None, *, fresh_private_requests=False):
    f={}
    def put(k,*lines):f[k]='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def say(text):return 'tellraw @s '+json.dumps({'text':text})
    def stop(c):return f'execute unless {c} run return 0'
    def need(c,note):return f'execute unless {c} run return run '+say(note)
    def setv(k,value,actor='@s'):return f'scoreboard players set {actor} {O+k} {value}'
    def button(label,cmd):return 'tellraw @s '+json.dumps({'text':label,'color':'aqua','clickEvent':{'action':'run_command','value':cmd}})
    put('load',f'scoreboard objectives add {O}input trigger',
        *(f'scoreboard objectives add {O+k} dummy' for k in (
            ['gate','pair','ok','slot','paid','take','refund','q1','q2','q3'] if site else ['gate'])),
        setv('gate',0,'#armed'),f'scoreboard players reset * {O}input')
    if not site:
        put('tick','return 0')
        return f
    r,_,_,_,pos,_=REALMS['articuno']
    x,y,z=pos
    center=next((b for px,py,pz,b in site['pad'] if (px,py,pz)==(x,y-1,z)),None)
    if tuple(site['anchor'])!=pos or site['code']!=r or len(site['pad'])!=9 or center is None:
        raise ValueError('Wrong Stillwing repair desk footprint')
    deps=[stop(f'score #armed {o} matches 1') for o in ('owca_gate','owpa_gate','owxt_gate','owxft_gate')]
    put('operator/arm',*deps,setv('gate',1,'#armed'),'return 1')
    put('operator/disarm',setv('gate',0,'#armed'),f'scoreboard players reset * {O}input','return 1')
    put('court',stop(f'score #armed {O}gate matches 1'),*deps,stop('dimension minecraft:overworld'),
        stop('entity @s[type=minecraft:player,gamemode=adventure,tag=owze.issued,scores={owz_realm=1}]'),
        stop('function origins_canonical_class:eligible/starter_slot_1'),
        stop(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..1.25]'),
        stop(f'loaded {x} {y} {z}'),stop(f'block {x} {y-1} {z} minecraft:{center}'),
        stop('function origins_canonical_arrival:pad/articuno'),'return 1')
    put('tick',stop(f'score #armed {O}gate matches 1'),
        f'execute as @a[scores={{{O}input=..-1}}] run '+setv('input',0),
        f'execute as @a[scores={{{O}input=1..}}] at @s run '+call('dispatch'),
        f'execute as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s if function {NS}:court run '+call('desk'))
    put('desk',f'scoreboard players enable @s {O}input',
        'execute unless entity @s[tag=owxk.intro] run '+say(f'Stillwing workbench: /trigger {O}input to inspect the repair kit recipe.'),
        'tag @s add owxk.intro')
    put('dispatch',
        f'execute if function {NS}:court if score @s {O}input matches 1 run '+call('menu'),
        f'execute if function {NS}:court if score @s {O}input matches 2 run '+call('craft'),
        f'execute if function {NS}:court if score @s {O}input matches 3 run '+call('repair'),
        setv('input',0))
    if fresh_private_requests:
        f['load']+=('scoreboard objectives add owxk_seen dummy\n'
                    'scoreboard objectives add owxk_age dummy\n'
                    'scoreboard objectives add owxk_left minecraft.custom:minecraft.leave_game\n'
                    'scoreboard objectives add owxk_lastleft dummy\n'
                    'scoreboard players reset * owxk_seen\n')
        purges=('scoreboard players reset * owxk_input','scoreboard players reset * owxk_seen')
        for operation in ('arm','disarm'):
            handler=f'operator/{operation}'
            f[handler]=f[handler].removesuffix('return 1\n')+'\n'.join((*purges,'return 1'))+'\n'
        marker=stop('function origins_canonical_class:eligible/starter_slot_1')
        f['court']=f['court'].replace(marker,'\n'.join((
            stop('entity @s[nbt={DeathTime:0s}]'),
            'execute if entity @s[nbt={Health:0.0f}] run return 0',marker)))
        put('tick',stop(f'score #armed {O}gate matches 1'),
            'execute store result score #now owxk_seen run time query gametime',
            f'execute as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s if function {NS}:court run '+call('present'),
            'scoreboard players reset @a[scores={owxk_input=1..}] owxk_input',
            'scoreboard players reset @a[scores={owxk_input=..-1}] owxk_input')
        put('present','scoreboard players add @s owxk_left 0',
            f'execute if score @s owxk_input matches 1.. run '+call('request'),
            'scoreboard players operation @s owxk_seen = #now owxk_seen',
            'scoreboard players operation @s owxk_lastleft = @s owxk_left',call('desk'))
        put('request',stop('score @s owxk_seen matches 0..'),
            stop('score @s owxk_left = @s owxk_lastleft'),
            'scoreboard players operation @s owxk_age = #now owxk_seen',
            'scoreboard players operation @s owxk_age -= @s owxk_seen',
            stop('score @s owxk_age matches 0..1'),call('dispatch'))
    put('menu',say('Two genuine Frostpine Timber (any combination of Q1–3) craft one basic Stillwing Repair Kit.'),
        button('[Craft one repair kit]',f'/trigger {O}input set 2'),
        'execute if score #articuno owxw_gate matches 1 unless score @s owxw_r1 matches 4 run '+
        button('[View first service circuit]','/trigger owxw_contract set 1'),
        'execute if score @s owxw_r1 matches 4 run '+
        button('[Apply basic kit to issued axe]',f'/trigger {O}input set 3'))
    plan=[]
    for i,(a,b) in enumerate(PAIRS,1):
        needed=f'if score @s {O}q{a} matches 2..' if a==b else f'if score @s {O}q{a} matches 1.. if score @s {O}q{b} matches 1..'
        plan.append(f'execute if score @s {O}pair matches 0 {needed} run '+setv('pair',i))
        recipe=((a,2),) if a==b else ((a,1),(b,1))
        commands=[setv('paid',0),setv('refund',0)]
        for q,qty in recipe:
            commands += [f'execute store result score @s {O}take run clear @s {TIMBER[q]} {qty}',
                         f'execute if score @s {O}take matches 1 run '+setv('refund',q),
                         f'scoreboard players operation @s {O}paid += @s {O}take']
        put('debit/'+str(i),*commands)
    put('craft',stop(f'function {NS}:court'),setv('pair',0),
        *(f'execute store result score @s {O}q{q} run clear @s {item} 0' for q,item in TIMBER.items()),*plan,
        need(f'score @s {O}pair matches 1..6','Bring two genuine Frostpine Timber.'),
        setv('slot',0),
        *(f'execute if score @s {O}slot matches 0 unless items entity @s {slot} * run '+call(f'place/{i}')
          for i,slot in enumerate(SLOTS,1)),
        need(f'score @s {O}slot matches 1..36','Free one hotbar or main inventory slot. No timber was spent.'),
        *(f'execute if score @s {O}pair matches {i} run '+call(f'debit/{i}') for i in range(1,7)),
        f'execute unless score @s {O}paid matches 2 run return run '+call('rollback'),
        say('One Stillwing Repair Kit crafted. Both Timber units were consumed.'))
    for i,slot in enumerate(SLOTS,1):
        put(f'place/{i}',setv('ok',0),
            f'execute unless items entity @s {slot} * store success score @s {O}ok run item replace entity @s {slot} with {KIT_STACK} 1',
            f'execute if score @s {O}ok matches 1 run '+setv('slot',i))
    put('rollback',
        *(f'execute if score @s {O}slot matches {i} run '+call(f'rollback/{i}')
          for i in range(1,37)),
        say('The craft was withheld because the ingredient debit did not complete.'))
    for i,slot in enumerate(SLOTS,1):
        put(f'rollback/{i}',
            stop(f'items entity @s {slot} {KIT}'),
            *(f'execute if score @s {O}paid matches 1 if score @s {O}refund matches {q} run return run '
              f'item replace entity @s {slot} with {TIMBER_STACK[q]} 1' for q in TIMBER),
            f'item replace entity @s {slot} with minecraft:air')
    put('repair',stop(f'function {NS}:court'),
        need('score @s owxw_r1 matches 4','Complete your first canonical service circuit before routine bench repairs.'),
        need(f'items entity @s weapon.mainhand {AXE}','Hold the approved Stillwing Hand Axe in your main hand.'),
        need(f'items entity @s weapon.offhand {KIT}','Hold one basic Stillwing Repair Kit in your offhand. Fine kits are not accepted.'),
        need('score @s owze_dur matches 0..3','Wait until at least nine uses are worn; the kit was not spent.'),
        setv('ok',0),f'execute store success score @s {O}ok run item modify entity @s weapon.offhand {NS}:consume_one',
        stop(f'score @s {O}ok matches 1'),'scoreboard players add @s owze_dur 9',say('Stillwing Hand Axe restored by nine working uses.'))
    return f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--evidence-root',type=Path)
    p.add_argument('--fresh-private-requests',action='store_true')
    a=p.parse_args()
    if a.fresh_private_requests and a.evidence_root is None:
        p.error('fresh private requests require the exact Stillwing court evidence')
    site=inputs(a.evidence_root/'landmarks',a.evidence_root/'neutral')[0]['articuno'] if a.evidence_root else None
    with ZipFile(a.output,'w') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS Stillwing Repair Kit (off)'}}))
        for tag in ('load','tick'):
            write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for name,commands in sorted(build(site,fresh_private_requests=a.fresh_private_requests).items()):
            write(f'data/{NS}/function/{name}.mcfunction',commands)
        if site:
            write(f'data/{NS}/item_modifier/consume_one.json',json.dumps(CONSUME_ONE))
            write('origins-stillwing-repair-court.json',json.dumps(site,sort_keys=True))


if __name__=='__main__':
    main()
