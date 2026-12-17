"""Quiet physical wayfinding for the exact wet fixture. Never processes a fishing action."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from frostpine_meltwater_fixture import BOWL, NAME
ROOT=Path(__file__).resolve().parents[1]
PINS=ROOT/'qa/gameplay/reviewed_rehearsals.json'
NS='origins_meltwater_marker'
GATE='owmm_gate'
CLOCK='owmm_clock'
NEAR='owmm_bank'
HINT='owmm_hint'
BANK=((-1289,105,-441),(-1287,105,-440))
CUES=((-1287,104,-441),(-1288,104,-442))


def contract(wet):
    digest=sha256(wet.read_bytes()).hexdigest()
    profiles=json.loads(PINS.read_text())
    found=[v for v in profiles.values() if v['wet_fixture_sha256']==digest]
    if len(found)!=1:
        raise ValueError('Require an exact reviewed five-cell hydrology package')
    with ZipFile(wet) as z:
        proof=json.loads(z.read('origins-meltwater-private-fixture.json'))
    if (proof.get('site')!=NAME or proof.get('start_off') is not True
            or proof.get('private_only') is not True or proof.get('fishing_or_reward_source') is not False
            or {tuple(p) for p in proof['targets']}!=BOWL
            or tuple(map(tuple,proof['stances']))!=BANK
            or proof['pins'].get('rehearsal_sha256')!=found[0]['archive_sha256']):
        raise ValueError('Meltwater bank and paired world witnesses differ')
    return digest,found[0]['archive_sha256']


def build():
    f={}
    def fn(name,*lines):
        f[name]='\n'.join(lines)+'\n'
    def call(name):
        return f'function {NS}:{name}'
    def require(cond):
        return 'execute unless '+cond+' run return 0'
    wet='function origins_meltwater_fixture:verify/wet'
    arrival='score #armed owca_gate matches 1'
    valid='gamemode=adventure,scores={owz_realm=1,owz_entry_safe=..0},nbt={DeathTime:0s}'
    clocks=[
        f'execute store result score #now {CLOCK} run time query gametime',
        f'scoreboard players operation #now {CLOCK} %= #period {CLOCK}',
    ]
    fn('load',*(f'scoreboard objectives add {obj} dummy' for obj in (GATE,CLOCK,NEAR,HINT)),
       f'scoreboard players set #period {CLOCK} 20',call('operator/disarm'))
    fn('operator/arm',require('dimension minecraft:overworld'),require(arrival),require(wet),
       f'scoreboard players set #armed {GATE} 1','return 1')
    fn('operator/disarm',f'scoreboard players set #armed {GATE} 0',call('flush'),'return 1')
    fn('flush',f'scoreboard players reset * {NEAR}',f'scoreboard players reset * {HINT}')
    fn('tick',require(f'score #armed {GATE} matches 1'),
       f'execute unless {arrival} run return run '+call('operator/disarm'),
       'execute in minecraft:overworld run '+call('observe'))
    fn('observe',f'execute unless {wet} run return run '+call('operator/disarm'),
       f'scoreboard players reset * {NEAR}',*clocks,
       *(f'execute positioned {x+.5} {y} {z+.5} as @a[{valid},distance=..0.75] at @s if dimension minecraft:overworld run '+call('bank')
          for x,y,z in BANK),
       f'execute as @a[scores={{{HINT}=1..}}] unless score @s {NEAR} matches 1 run scoreboard players reset @s {HINT}',
       *(f'execute if score #now {CLOCK} matches {beat} positioned {x+.5} {y+.72:g} {z+.5} if entity @a[{valid},distance=..9] run particle minecraft:bubble_column_up ~ ~ ~ .10 .04 .10 0 2 normal @a[{valid},distance=..9]'
           for beat,(x,y,z) in zip((0,10),CUES,strict=True)))
    fn('bank',f'scoreboard players set @s {NEAR} 1',
       f'execute unless score @s {HINT} matches 1 if items entity @s weapon.mainhand minecraft:fishing_rod run '+call('hint'))
    fn('hint',f'scoreboard players set @s {HINT} 1','title @s actionbar '+json.dumps(
        {'text':NAME+' · Watch for a sharp dip; these gentle bubbles mark the water.','color':'aqua'},separators=(',',':')))
    return f


def export(out,wet):
    digest,source=contract(wet)
    data=build()
    with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        def put(name,body):
            info=ZipInfo(name,(2026,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            z.writestr(info,body)
        put('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':NAME+' surface marker (private OFF)'}}))
        for stage in ('load','tick'):
            put(f'data/minecraft/tags/function/{stage}.json',json.dumps({'values':[NS+':'+stage]}))
        for name,body in sorted(data.items()):
            put(f'data/{NS}/function/{name}.mcfunction',body)
        put('origins-meltwater-marker-proof.json',json.dumps({'fixture_sha256':digest,'source_archive_sha256':source,
           'only_particles_and_bank_hint':True,'active_on_load':False,'reads_or_reels_bobber':False,
           'reward_or_spawn':False,'visual_client_verified':False},sort_keys=True))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--wet-fixture',type=Path,required=True)
    a=p.parse_args()
    export(a.output,a.wet_fixture)
