"""Private adapter for existing canonical A/B talents; no combat effects."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

ROOT=Path(__file__).resolve().parent
NS='origins_canonical_talents'
TRIGGER='owtal_tree'
GATE='owtal_gate'
REQUEST='owtal_request'
SUM='owtal_sum'
RULES=(ROOT/'combat'/'progression_registry.mjs').read_text()

def read_registry(name):
    a=re.search(rf'(?m)^export const {name}=Object.freeze\(\[([0-9,]+)\]\);$',RULES)
    if not a:
        raise ValueError('Missing exact progression constant: '+name)
    return tuple(map(int,a[1].split(',')))

XP=read_registry('XP')
NODES=read_registry('TALENT')
if XP!=(0,1,3,6,10,15,21,28,36,45) or NODES!=(2,4,7,10):
    raise ValueError('Progression registry changed; review the canonical talent adapter')


def compile_functions():
    f={}
    def fn(key,*lines):f[key]='\n'.join(lines)+'\n'
    def require(cond):return 'execute unless '+cond+' run return 0'
    def call(key):return f'function {NS}:{key}'
    def say(msg):return 'tellraw @s '+json.dumps(msg,ensure_ascii=False,separators=(',',':'))
    def component(t,**kw):return dict(text=t,**kw)
    def button(node,branch):
        return component(f'[{branch}]',color='gold',
                         clickEvent={'action':'run_command','value':f'/trigger {TRIGGER} set {code(node,branch)}'})

    def code(node,b):return node*10+({'A':1,'B':2}[b])

    enabled=(require(f'score #talents {GATE} matches 1'),
             require('score #armed owca_gate matches 1'),require('score #armed owpa_gate matches 1'))
    fn('load',f'scoreboard objectives add {GATE} dummy',
       f'scoreboard objectives add {TRIGGER} trigger',
       f'scoreboard objectives add {REQUEST} dummy',
       f'scoreboard objectives add {SUM} dummy',
       f'scoreboard players set #talents {GATE} 0',
       f'scoreboard players reset * {TRIGGER}',
       f'scoreboard players reset * {REQUEST}')
    fn('operator/arm',*enabled[1:],
       f'scoreboard players reset * {TRIGGER}',f'scoreboard players reset * {REQUEST}',
       f'scoreboard players set #talents {GATE} 1','return 1')
    fn('operator/disarm',f'scoreboard players set #talents {GATE} 0',
       f'scoreboard players reset * {TRIGGER}',
       f'scoreboard players reset * {REQUEST}','return 1')
    scope='origins_canonical_class:eligible/starter_slot_1'
    fn('drop_requests',f'scoreboard players reset @a {TRIGGER}',
       f'scoreboard players reset @a {REQUEST}','return 0')
    fn('tick',*(cond.replace('return 0','return run '+call('drop_requests')) for cond in enabled),
       f'execute as @a at @s unless function {scope} run scoreboard players reset @s {TRIGGER}',
       f'execute as @a[gamemode=adventure,scores={{owzp_class=1..6}}] at @s if dimension minecraft:overworld if function {scope} run '+call('client'))
    fn('client',f'execute unless score @s {TRIGGER} matches 0 if score @s {TRIGGER} matches -2147483648..2147483647 run '+call('request'),
       f'scoreboard players enable @s {TRIGGER}')

    # The stored profile must already have exactly one earned point per level
    # after accounting for both branches, regardless of which realm/class.
    levels=[]
    for i,low in enumerate(XP,1):
        high=XP[i]-1 if i<len(XP) else XP[-1]
        levels.append(f'execute if score @s owzp_lv matches {i} if score @s owzp_xp matches {low}..{high} run return 1')
    fn('matches_curve',*levels,'return 0')
    fn('eligible',*enabled,require('function '+scope),
       require(f'function {NS}:matches_curve'),
       require('score @s owzp_pt matches 0..9'),
       *(require(f'score @s owzp_t{node} matches 0..2') for node in NODES),
       *(f'execute if score @s owzp_t{node} matches 1..2 unless score @s owzp_lv matches {node}.. run return 0' for node in NODES),
       f'scoreboard players operation @s {SUM} = @s owzp_pt',
       *(f'execute if score @s owzp_t{node} matches 1..2 run scoreboard players add @s {SUM} 1' for node in NODES),
       f'scoreboard players add @s {SUM} 1',
       require(f'score @s {SUM} = @s owzp_lv'),
       'return 1')
    fn('request',f'scoreboard players operation @s {REQUEST} = @s {TRIGGER}',
       f'scoreboard players set @s {TRIGGER} 0',call('dispatch'),
       f'scoreboard players set @s {REQUEST} 0')
    fn('dispatch',
       f'execute unless function {NS}:eligible run return run '+say(component('Talent ledger unavailable; no points changed.',color='yellow')),
       f'execute if score @s {REQUEST} matches 1 run return run '+call('menu'),
       *(f'execute if score @s {REQUEST} matches {code(n,b)} run return run '+call(f'choose/{n}/{b.lower()}')
         for n in NODES for b in 'AB'),'return 0')
    menu=[say(component('Talents · Permanent choices (no combat effects in this build)',color='aqua')),
          say([component('Unspent points: '),{'score':{'name':'@s','objective':'owzp_pt'}}])]
    for n in NODES:
        opts=say([component(f'Level {n}: '),button(n,'A'),component('  '),button(n,'B')])
        menu.extend((
            f'execute unless score @s owzp_lv matches {n}.. run '+say(component(f'Level {n}: Locked (reach level {n}).',color='gray')),
            f'execute if score @s owzp_t{n} matches 1 run '+say(component(f'Level {n}: A selected.',color='green')),
            f'execute if score @s owzp_t{n} matches 2 run '+say(component(f'Level {n}: B selected.',color='green')),
            f'execute if score @s owzp_lv matches {n}.. if score @s owzp_t{n} matches 0 unless score @s owzp_pt matches 1.. run '+say(component(f'Level {n}: No points available.',color='gray')),
            f'execute if score @s owzp_lv matches {n}.. if score @s owzp_t{n} matches 0 if score @s owzp_pt matches 1.. run '+opts,
        ))
        for b in 'AB':
            fn(f'choose/{n}/{b.lower()}',
               require(f'function {NS}:eligible'),
               require(f'score @s {REQUEST} matches {code(n,b)}'),
               f'scoreboard players set @s {REQUEST} 0',
               require(f'score @s owzp_lv matches {n}..10'),
               require('score @s owzp_pt matches 1..9'),
               f'execute unless score @s owzp_t{n} matches 0 run return run '+say(component('That talent is already chosen; no points spent.',color='yellow')),
               f'scoreboard players set @s owzp_t{n} '+str(1 if b=='A' else 2),
               'scoreboard players remove @s owzp_pt 1',
               say(component(f'Level {n} branch {b} saved. One point spent. No combat effect applied.',color='green')),
               'return 1')
    fn('menu',*menu,'return 1')
    return f


def write(path):
    f=compile_functions()
    with ZipFile(path,'x') as z:
        def put(k,text):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),text,ZIP_DEFLATED,compresslevel=9)
        put('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Canonical talent choices (off)'}}))
        for tag in ('load','tick'):
            put(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for key,commands in sorted(f.items()):
            put(f'data/{NS}/function/{key}.mcfunction',commands)
        put('origins-talent-policy.json',json.dumps({
            'armed_on_load':False,'choice_levels':NODES,'branches':['A','B'],
            'combat_effects':False,'point_source':'canonical earned progression only'},sort_keys=True))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    write(p.parse_args().out)
