"""Private canonical starter gathering tools: existing identities, empty-slot-only."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from canonical_arrival import REALMS, inputs
from realm_harvest import PROFILES, item
from stillwing_economy import give

NS='origins_canonical_tool_issue'
GATE='owxt_gate'
TRIGGER='owxt_tool'
PLACED='owxt_placed'
SLOTS=tuple([f'hotbar.{i}' for i in range(9)]+[f'inventory.{i}' for i in range(27)])
TAGS={'articuno':'owze.issued','zapdos':'owrh.issued2','moltres':'owrh.issued3'}
OBJECTIVES=('owze_id','owze_lvl','owze_dur','owze_swing','owrh_id','owrh_rank','owrh_uses2','owrh_uses3','owrh_swing')
TOOLS={
    'articuno':('Stillwing Hand Axe',give('wooden_axe',423210,'tool:1b','Stillwing Hand Axe',',unbreakable={}').removeprefix('give @s ').removesuffix(' 1')),
    **{key:(p['tool_name'],item(p,'tool')) for key,p in PROFILES.items()},
}


def build(sites=None):
    f={}
    def put(key,*lines):f[key]='\n'.join(lines)+'\n'
    def call(key):return f'function {NS}:{key}'
    def say(text):return 'tellraw @s '+json.dumps({'text':text})
    def stop(cond):return f'execute unless {cond} run return 0'
    put('load',f'scoreboard objectives add {GATE} dummy',f'scoreboard objectives add {TRIGGER} trigger',
        f'scoreboard objectives add {PLACED} dummy',
        *(f'scoreboard objectives add {obj} dummy' for obj in (OBJECTIVES if sites else ())),
        *(('scoreboard players add #next owze_id 0','scoreboard players add #next owrh_id 0') if sites else ()),
        f'scoreboard players set #armed {GATE} 0',f'scoreboard players reset * {TRIGGER}')
    if not sites:
        put('tick','return 0')
        return f
    dependencies=[stop('score #armed owca_gate matches 1'),stop('score #armed owpa_gate matches 1')]
    put('operator/arm',*dependencies,f'scoreboard players set #armed {GATE} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {GATE} 0',f'scoreboard players reset * {TRIGGER}','return 1')
    scope=[stop(f'score #armed {GATE} matches 1'),*dependencies,
           stop('dimension minecraft:overworld'),
           stop('entity @s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s}]'),
           stop('function origins_canonical_class:eligible/starter_slot_1')]
    put('scope',*scope,'return 1')
    tick=[stop(f'score #armed {GATE} matches 1'),
          f'execute as @a unless score @s owz_realm matches 1..3 run scoreboard players reset @s {TRIGGER}',
          f'scoreboard players reset @a[gamemode=!adventure] {TRIGGER}']
    all_prior='@s['+','.join('tag=!'+tag for tag in TAGS.values())+',tag=!owxt.issued]'
    for realm,site in sites.items():
        r,label,_,_,anchor,_=REALMS[realm]
        if list(site['anchor'])!=list(anchor) or site['code']!=r or len(site['pad'])!=9:
            raise ValueError('Issue point differs from the canonical court')
        x,y,z=anchor
        floor=next((material for px,py,pz,material in site['pad'] if (px,py,pz)==(x,y-1,z)),None)
        if floor is None:
            raise ValueError('Missing exact verified issue tile')
        tool_name,spec=TOOLS[realm]
        tick.append(f'execute as @a[gamemode=adventure,scores={{owz_realm={r}}}] at @s run '+call('player/'+realm))
        # Site binding checks both the exact center tile and the authoritative 3x3 pad.
        put('court/'+realm,stop('function '+NS+':scope'),
            stop(f'score @s owz_realm matches {r}'),
            stop(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..1]'),
            stop(f'loaded {x} {y} {z}'),stop(f'block {x} {y-1} {z} minecraft:{floor}'),
            stop(f'function origins_canonical_arrival:pad/{realm}'),'return 1')
        put('player/'+realm,
            f'execute if score @s {TRIGGER} matches 1 run '+call('issue/'+realm),
            f'execute if score @s {TRIGGER} matches ..-1 run scoreboard players set @s {TRIGGER} 0',
            f'execute if score @s {TRIGGER} matches 1.. run scoreboard players set @s {TRIGGER} 0',
            f'execute if function {NS}:court/{realm} if entity {all_prior} run '+call('desk/'+realm))
        put('desk/'+realm,f'scoreboard players enable @s {TRIGGER}',
            'execute unless entity @s[tag=owxt.intro] run '+say(f'{label} supply desk: /trigger {TRIGGER} to claim your {tool_name}.'),
            'tag @s add owxt.intro')
        put('issue/'+realm,
            # Consume request even if stale, geographically wrong or already issued.
            stop(f'score @s {TRIGGER} matches 1'),f'scoreboard players set @s {TRIGGER} 0',
            stop(f'function {NS}:court/{realm}'),
            f'execute unless entity {all_prior} run return run '+say('A starter tool has already been issued to this account.'),
            f'scoreboard players set @s {PLACED} 0',
            *(f'execute if score @s {PLACED} matches 0 unless items entity @s {slot} * '
              f'store success score @s {PLACED} run item replace entity @s {slot} with {spec} 1' for slot in SLOTS),
            f'execute unless score @s {PLACED} matches 1 run return run '+say('Clear one hotbar or main inventory slot; nothing was issued.'),
            'tag @s add owxt.issued',f'tag @s add {TAGS[realm]}',call('init/'+realm),
            say(f'{tool_name} issued · 12 working uses. The local tool is recorded on this account.'))
        prefix='owze' if r==1 else 'owrh'
        rank='owze_lvl' if r==1 else 'owrh_rank'
        wear='owze_dur' if r==1 else f'owrh_uses{r}'
        put('init/'+realm,
            f'execute unless score @s {prefix}_id matches 1.. run '+call(f'identity/{prefix}'),
            f'execute unless score @s {rank} matches 1.. run scoreboard players set @s {rank} 1',
            f'scoreboard players set @s {wear} 12',f'scoreboard players add @s {prefix}_swing 0')
    for prefix in ('owze','owrh'):
        put(f'identity/{prefix}',f'scoreboard players add #next {prefix}_id 1',
            f'scoreboard players operation @s {prefix}_id = #next {prefix}_id')
    put('tick',*tick)
    return f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--evidence-root',type=Path)
    a=p.parse_args()
    data=inputs(a.evidence_root/'landmarks',a.evidence_root/'neutral')[0] if a.evidence_root else None
    with ZipFile(a.output,'w') as z:
        def file(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        file('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS canonical gathering tool issuance (off)'}}))
        for tag in ('load','tick'):
            file(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for name,lines in sorted(build(data).items()):
            file(f'data/{NS}/function/{name}.mcfunction',lines)
        if data:
            file('origins-canonical-gathering-tool-courts.json',json.dumps(data,sort_keys=True))


if __name__=='__main__':
    main()
