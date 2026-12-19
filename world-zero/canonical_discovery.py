"""Discover physically audited ORIGINS places; no rewards, spawn, or progression mutation."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re

from canonical_arrival import write, REALMS
from expedition_brief import attach
from private_entry_profile import emit as private_entry, SCORE as ENTRY_SCORE
from stormlee_first_hunt import SCORE as TRAIL_SCORE, emit as emit_first_hunt_trail, verified as trail_verified
from world_waypoints import FIELDS,DUNGEONS,HUNTS,slug

N='origins_canonical_discovery'
ARM='owdsc_gate'
INPUT='owdsc_journal'
TIME='owdsc_clock'
EXPECTED={slug(x[1]):(r,'sanctuary') for r,x in REALMS.items()}
EXPECTED.update({slug(n):(r,'field') for n,(r,_) in FIELDS.items()})
EXPECTED.update({slug(n):(r,'dungeon') for n,r in DUNGEONS.items()})
EXPECTED.update({slug(n):(r,'hunt') for r,n,*_ in HUNTS})

def checked(doc):
    if (doc.get('native_minecraft_decode') is not True or doc.get('region_readback_verified') is not True
            or doc.get('complete_campaign_runtime') is not False):
        raise ValueError('A native source-only region audit is required')
    rows=doc['waypoints']
    if {r['id'] for r in rows}!=set(EXPECTED) or len(rows)!=len(EXPECTED):
        raise ValueError('Expected the exact three-realm waypoint set')
    for row in rows:
        p=row['feet']
        if (row['id']!=slug(row['name']) or (row['realm'],row['category'])!=EXPECTED[row['id']]
                or type(p) is not list or len(p)!=3 or any(type(v) is not int for v in p)
                or not -64<p[1]<319 or max(abs(p[0]),abs(p[2]))>10000
                or not re.fullmatch(r'[a-z0-9_]+',row['floor'])
                or (row['category']=='dungeon' and row.get('level') not in (3,6,10))
                or type(row['steps_from_archive']) is not int or row['steps_from_archive']<=0):
            raise ValueError(f"Invalid physical waypoint: {row['id']}")
    for realm in REALMS:
        tiers=sorted(r["level"] for r in rows if r["realm"]==realm and r["category"]=="dungeon")
        if tiers!=[3,6,10]:raise ValueError(f"Invalid dungeon milestones for {realm}")
    return rows

def build(doc, *, private_entry_profile=False, private_survey_brief=False):
    rows=checked(doc)
    first_hunt=trail_verified(doc)
    files={}
    def json_(p,o):files[p]=json.dumps(o,ensure_ascii=False)+'\n'
    def fn(k,*lines):files[f'data/{N}/function/{k}.mcfunction']='\n'.join(lines)+'\n'
    def select(text):return 'tellraw @s '+json.dumps(text,ensure_ascii=False)
    def action(text):return 'title @s actionbar '+json.dumps(text,ensure_ascii=False)
    trail_button='execute if score @s owz_realm matches 2 run '+select(
        {'text':'[Stormlee First Hunt Trail]','color':'aqua','clickEvent':
            {'action':'run_command','value':f'/trigger {INPUT} set 4'}})
    json_('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS – Canonical Discovery OFF'}})
    for k in ('load','tick'):json_(f'data/minecraft/tags/function/{k}.json',{'values':[f'{N}:{k}']})
    gates=[f'execute unless score #armed {ARM} matches 1 run return 0',
           'execute unless score #armed owca_gate matches 1 run return 0']
    fn('load',f'scoreboard objectives add {ARM} dummy',f'scoreboard objectives add {TIME} dummy',
       f'scoreboard objectives add {INPUT} trigger',f'scoreboard players set #armed {ARM} 0',
       f'scoreboard players set #frame {TIME} 0',f'scoreboard players reset * {INPUT}',
       *((f'scoreboard objectives add {TRAIL_SCORE} dummy',) if first_hunt else ()),
       *((f'scoreboard objectives add {ENTRY_SCORE} dummy',
          f'scoreboard players set #phase {ENTRY_SCORE} 0') if private_entry_profile else ()))
    fn('operator/arm','execute unless score #armed owca_gate matches 1 run return 0',
       f'scoreboard players set #armed {ARM} 1','return 1')
    fn('operator/disarm',f'scoreboard players set #armed {ARM} 0',f'scoreboard players reset * {INPUT}','return 1')
    fn('tick',*gates,f'scoreboard players add #frame {TIME} 1',
       f'execute if score #frame {TIME} matches 10.. run function {N}:pulse')
    fn('pulse',f'scoreboard players set #frame {TIME} 0',
       f'execute as @a[gamemode=adventure,scores={{owz_realm=1..3}}] at @s if dimension minecraft:overworld run function {N}:player')
    fn('player',f'execute if score @s {INPUT} matches 1 run function {N}:journal',
       f'execute if score @s {INPUT} matches 2 run function {N}:brief',
       *((f'execute if score @s {INPUT} matches 3 run function origins_canonical_survey:guide',) if private_survey_brief else ()),
       *((f'execute if score @s {INPUT} matches 4 run function {N}:stormlee_trail/menu',
          f'function {N}:stormlee_trail/advance') if first_hunt else ()),
       f'execute unless score @s {INPUT} matches 0 run scoreboard players set @s {INPUT} 0',
       f'scoreboard players enable @s {INPUT}',f'function {N}:scan')
    scans=[]
    entries=[]
    for w in rows:
        ident=w['id'];x,y,z=w['feet'];tag=f'owdsc.{ident}'
        scan=f'execute if entity @s[tag=!{tag},x={x+.5},y={y+.1},z={z+.5},distance=..2.25,nbt={{OnGround:1b}}] '
        scans.append(scan+f'if function {N}:check/{ident} run return run function {N}:found/{ident}')
        fn('check/'+ident,f'execute unless loaded {x} {y-1} {z} run return 0',
           f'execute unless block {x} {y-1} {z} minecraft:{w["floor"]} run return 0',
           f'execute unless block {x} {y} {z} minecraft:air run return 0',
           f'execute unless block {x} {y+1} {z} minecraft:air run return 0','return 1')
        detail=f' · Level {w["level"]}' if 'level' in w else ''
        msg=[{'text':'Discovered: ','color':'gold'},{'text':w['name']+detail,'color':'aqua'}]
        fn('found/'+ident,f'execute if entity @s[tag={tag}] run return 0',
           f'tag @s add {tag}',action(msg),
           *((trail_button,) if first_hunt and ident=='stormlee_sanctuary' else ()),
           'execute unless entity @s[tag=owdsc.intro] run '+select(
               {'text':'[Open Trail Journal]','color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {INPUT}'}}),
           'tag @s add owdsc.intro','return 1')
        entries.append(f'execute if entity @s[tag={tag}] run '+select(
            {'text':f'{w["name"]}{detail} · {x}, {y}, {z}','color':'gray'}))
    fn('scan',*scans)
    fn('journal',f'scoreboard players set @s {INPUT} 0',
       select({'text':'Trail Journal · discovered places','color':'gold'}),
       select({'text':'[Expedition Brief]','color':'aqua','clickEvent':
               {'action':'run_command','value':f'/trigger {INPUT} set 2'}}),
       *((select({'text':'[Next survey checkpoint]','color':'aqua','clickEvent':
                 {'action':'run_command','value':f'/trigger {INPUT} set 3'}}),) if private_survey_brief else ()),
       *((trail_button,) if first_hunt else ()),
       'execute unless entity @s[tag=owdsc.intro] run '+select({'text':'Visit a marked place to begin.','color':'gray'}),
       *entries)
    attach(rows,fn,select,lambda name:f'function {N}:{name}',survey_navigation=private_survey_brief)
    if first_hunt:emit_first_hunt_trail(first_hunt,fn,select,N)
    if private_entry_profile:private_entry(fn,N)
    return files

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--region-proof',required=True,type=Path)
    p.add_argument('--private-entry-profile',action='store_true')
    p.add_argument('--private-survey-brief',action='store_true')
    a=p.parse_args()
    write(a.output,build(json.loads(a.region_proof.read_text()),private_entry_profile=a.private_entry_profile,
                         private_survey_brief=a.private_survey_brief))
