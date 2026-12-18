"""Compile the opt-in, source-bound canonical level 4–10 expedition license."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'encounters'/'starter'))
from build_starter import load_manifest

NS='origins_canonical_survey'
GATE='owsuv_gate'
LEDGER='owsuv_step'
CLOCK='owsuv_time'
ROUTES=(
    (1,'Moraine Intake','moraine','Iceglass Relay','iceglass'),
    (2,'Reedglass Sluice','reedglass','Fulgar Runworks','fulgar'),
    (3,'Cinderline Quarry','cinderline','Blackglass Hoist','blackglass'),
)
# Read, do not fork the approved canonical cumulative progression curve.
CURVE=tuple(map(int,re.search(r'export const XP=Object.freeze\(\[([\d,]+)\]\);',
                              (ROOT/'combat'/'progression_registry.mjs').read_text())[1].split(',')))
if CURVE!=(0,1,3,6,10,15,21,28,36,45):
    raise ValueError('Canonical progression curve changed; review the expedition schedule')


def binding(manifest):
    rooms=load_manifest(manifest)
    routes=[]
    for realm,starter,first,middle,second in ROUTES:
        selected=[]
        for title,site,lv,stops in ((starter,first,3,('prepare','test','combine')),
                                    (middle,second,6,('prepare','test','combine','return'))):
            r=rooms[site]
            if (r['realmCode'],r['minimumLevel'])!=(realm,lv):
                raise ValueError('Incompatible reviewed room')
            for stop in stops:
                at=r['anchors'][stop]
                floor=r['supports'][stop]
                if not re.fullmatch(r'(?:minecraft:)?[a-z0-9_]+',floor):
                    raise ValueError('Unrecognised physical floor')
                selected.append(dict(site=site,title=title,stop=stop,feet=at,floor=floor,
                                     minimum_level=lv,source_sha256=r['proofSha256']))
        if len({q['feet'] for q in selected})!=7:
            raise ValueError('Survey waypoints must be physically distinct')
        routes.append((realm,selected))
    return routes


def build(manifest=None):
    authored=binding(manifest) if manifest else []
    f={}
    def fn(key,*lines):f[key]='\n'.join(lines)+'\n'
    def call(key):return f'function {NS}:{key}'
    def tell(s):return 'tellraw @s '+json.dumps({'text':s,'color':'gold'},ensure_ascii=False)
    def need(req):return 'execute unless '+req+' run return 0'
    fn('load',f'scoreboard objectives add {GATE} dummy',
       f'scoreboard players set #survey {GATE} 0',
       *((
        f'scoreboard objectives add {LEDGER} dummy',
        f'scoreboard objectives add {CLOCK} dummy',
        f'scoreboard players set #survey {CLOCK} 0',
       ) if authored else ()))
    if not authored:
        fn('tick','return 0')
        return f
    gates=(need('score #armed owca_gate matches 1'),need('score #armed owpa_gate matches 1'))
    fn('operator/arm',*gates,f'scoreboard players set #survey {GATE} 1','return 1')
    fn('operator/disarm',f'scoreboard players set #survey {GATE} 0','return 1')
    enabled=(need(f'score #survey {GATE} matches 1'),*gates)
    fn('tick',*enabled,f'scoreboard players add #survey {CLOCK} 1',
       f'execute if score #survey {CLOCK} matches 10.. run '+call('survey'))
    player='@s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},scores={owz_entry_safe=..0,owxw_xp_step=3,owzp_class=1..6,owzp_lv=3..9}]'
    fns=[]
    guides=[]
    for realm,stops in authored:
        candidates=[]
        tips=[]
        for i,m in enumerate(stops,1):
            old=i+2
            new=old+1
            if old<m['minimum_level']:
                raise ValueError('Survey cannot bypass normal level requirement')
            x,y,z=m['feet']
            at=f'@s[x={x+.5},y={y},z={z+.5},distance=..0.8]'
            floor=m['floor'] if ':' in m['floor'] else 'minecraft:'+m['floor']
            name=f'waypoint/{realm}/{i}'
            marker={'prepare':'preparation station','test':'survey station','combine':'inner station','return':'return path'}[m['stop']]
            hint=tell(f'Checkpoint {i}/7 · {m["title"]} · {marker} · {x}, {y}, {z}. Reconnaissance only.')
            prev=(f'unless score @s {LEDGER} matches 1..' if i==1 else f'if score @s {LEDGER} matches {i-1}')
            tips.append(f'execute {prev} if score @s owzp_lv matches {old} if score @s owzp_xp matches {CURVE[old-1]} run return run '+hint)
            candidates.append(f'execute if entity {at} if score @s owzp_lv matches {old} if score @s owzp_xp matches {CURVE[old-1]} run return run '+call(name))
            # Native death can leave DeathTime at zero until the next world tick.
            # Do not consume a signed survey waypoint while the grounded actor is dead.
            fn(name,*enabled,need('dimension minecraft:overworld'),need(f'entity {player}'),
               'execute if entity @s[nbt={Health:0.0f}] run return 0',
               need(f'entity {at}'),need(f'score @s owpa_home matches {realm}'),
               need(f'score @s owz_realm matches {realm}'),need(f'score @s owxw_r{realm} matches 4'),
               need(f'score @s owzp_xp matches {CURVE[old-1]}'),
               need(f'score @s owzp_lv matches {old}'),need(f'score @s owzp_pt matches 0..{old-1}'),
               need(f'loaded {x} {y} {z}'),need(f'block {x} {y-1} {z} {floor}'),
               need(f'block {x} {y} {z} minecraft:air'),need(f'block {x} {y+1} {z} minecraft:air'),
               f'scoreboard players add @s {LEDGER} 0',
               need(f'score @s {LEDGER} matches {i-1}'),
               f'scoreboard players set @s {LEDGER} {i}',
               f'scoreboard players set @s owzp_xp {CURVE[new-1]}',
               f'scoreboard players set @s owzp_lv {new}',
               'scoreboard players add @s owzp_pt 1',
               tell(f'{m["title"]} · expediente de reconocimiento {i}/7 · Nivel {new}. No es victoria de mazmorra.'),
               'return 1')
        fn(f'realm/{realm}',*candidates,'return 0')
        fn(f'guide/{realm}',*tips,tell('No next survey checkpoint matches your level and ledger.'),'return 1')
        guides.append(f'execute if score @s owz_realm matches {realm} if score @s owpa_home matches {realm} run return run '+call(f'guide/{realm}'))
        fns.append(f'execute as @a[gamemode=adventure,scores={{owz_realm={realm},owzp_lv=3..9,owxw_xp_step=3}}] at @s if dimension minecraft:overworld run '+call(f'realm/{realm}'))
    fn('survey',f'scoreboard players set #survey {CLOCK} 0',*fns)
    fn('guide',need('dimension minecraft:overworld'),need('entity @s[type=minecraft:player,gamemode=adventure]'),
       f'execute unless score #survey {GATE} matches 1 run return run '+tell('The survey is inactive.'),
       *gates,
       f'execute if score @s {LEDGER} matches 7 if score @s owzp_lv matches 10 run return run '+tell('All seven survey checkpoints are recorded.'),
       'execute unless score @s owxw_xp_step matches 3 run return run '+tell('Complete the first service circuit before surveying dungeon routes.'),
       *guides,'return 0')
    return f


def write(manifest,out):
    files=build(manifest)
    with ZipFile(out,'x') as z:
        def put(k,text):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),text,ZIP_DEFLATED,compresslevel=9)
        put('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Canonical expedition progression (off)'}}))
        for tag in ('load','tick'):
            put(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for key,commands in sorted(files.items()):
            put(f'data/{NS}/function/{key}.mcfunction',commands)
        put('origins-survey-progression.json',json.dumps({
            'armed_on_load':False,'manifest_sha256':sha256(manifest.read_bytes()).hexdigest(),
            'canonical_xp_curve':CURVE,'guardian_victory':False,'player_tested':False},sort_keys=True))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    write(a.manifest,a.out)
