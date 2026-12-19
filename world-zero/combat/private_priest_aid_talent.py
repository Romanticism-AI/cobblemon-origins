"""Optional level-4 A/B support on the verified private Priest aid fixture."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json

from private_priest_aid import COOLDOWN, NS, PROOF, build as base

GATE='owpr4_gate'
FLAG=f'score #armed {GATE} matches 1'
CHOICE='owpr4_choice'
ROOT=f'data/{NS}/function/'
RECOVERY=150


def content(proof, *, historical_replay=False, frostpine_field=False):
    files=base(proof,historical_replay=historical_replay,frostpine_field=frostpine_field)
    def fn(key,*lines):files[ROOT+key+'.mcfunction']='\n'.join(lines)+'\n'
    def need(rule):return f'execute unless {rule} run return 0'
    def execute(key):return f'function {NS}:{key}'
    def change(key,before,after):
        path=ROOT+key+'.mcfunction'
        if files[path].count(before)!=1:raise ValueError('Original Priest authority changed: '+key)
        files[path]=files[path].replace(before,after,1)
    ext=ROOT+'load.mcfunction'
    files[ext]+=(f'scoreboard objectives add {GATE} dummy\nscoreboard objectives add {CHOICE} dummy\n'
                 f'scoreboard players set #armed {GATE} 0\nscoreboard players set #aid {CHOICE} 0\n')
    change('operator/disarm','scoreboard players set #armed owpy_gate 0',
           f'scoreboard players set #armed {GATE} 0\nscoreboard players set #aid {CHOICE} 0\n'
           'scoreboard players set #armed owpy_gate 0')
    fn('talent4/arm',need('score #armed owpy_gate matches 1'),
       need('score #talents owtal_gate matches 1'),need('dimension minecraft:overworld'),
       *(need('function '+rule) for rule in
         (('origins_canonical_drills:world','origins_canonical_drills:geometry/witness') if frostpine_field
          else ('origins_canonical_arrival:pad/articuno',))),
       f'scoreboard players set #armed {GATE} 1','return 1')
    fn('talent4/disarm',f'scoreboard players set #armed {GATE} 0',
       f'scoreboard players set #aid {CHOICE} 0','return 1')
    fn('talent4/select',f'scoreboard players set #aid {CHOICE} 0',
       need(FLAG),need(execute('scope')),
       need('score @s owzp_class matches 5'),need('score @s owzp_lv matches 4..10'),
       need('function origins_canonical_talents:eligible'),
       need('score @s owzp_t4 matches 1..2'),
       f'scoreboard players operation #aid {CHOICE} = @s owzp_t4','return 1')
    fn('talent4/ward',need(FLAG),need('score #talents owtal_gate matches 1'),need(execute('scope')),
       need(f'score #aid {CHOICE} matches 1'),need('score #effect owpy_ok matches 1'),
       'execute if entity @s[nbt={active_effects:[{id:"minecraft:resistance"}]}] run return 0',
       'effect give @s minecraft:resistance 2 0 true','return 1')
    # Original live-health revalidation, successful native healing and
    # unique recipient choice all precede the optional secondary effect.
    change('apply','execute if score #effect owpy_ok matches 1 run tellraw',
           f'execute if score #effect owpy_ok matches 1 run {execute("talent4/ward")}\n'
           'execute if score #effect owpy_ok matches 1 run tellraw')
    change('cast','scoreboard players set #effect owpy_ok 0',
           'scoreboard players set #effect owpy_ok 0\n'+execute('talent4/select'))
    change('cast',f'scoreboard players set @s owpy_cool {COOLDOWN}',
           f'scoreboard players set @s owpy_cool {COOLDOWN}\n'
           f'execute if score #aid {CHOICE} matches 2 run scoreboard players set @s owpy_cool {RECOVERY}')
    # Clear the scratch after the target phase on all paths, including failure.
    change('cast','execute if score #eligible owpy_ok matches 0 run return run tellraw',
           f'execute unless score #effect owpy_ok matches 1 run scoreboard players set #aid {CHOICE} 0\n'
           'execute if score #eligible owpy_ok matches 0 run return run tellraw')
    change('cast','tellraw @s {"text": "Private Priest aid sent."}',
           f'scoreboard players set #aid {CHOICE} 0\ntellraw @s {{"text": "Private Priest aid sent."}}')
    files['origins-private-priest-aid-talent.json']=json.dumps({
        'default_off':True,'replaces_private_priest_aid':True,'must_not_coinstall':True,
        'source_proof':PROOF,'level':4,'approved_alfa_balance':False,'native_gameplay_tested':False,
        'A':{'name':'Shelter Aftercare','native_resistance_seconds':2,'cooldown_ticks':COOLDOWN,
             'target':'same unique wounded consenting ally after actual successful heal',
             'preserves_preexisting_resistance':True},
        'B':{'name':'Steady Hands','cooldown_ticks':RECOVERY,'positive_cast_only':True},
        'costs_program_points':False,'starts_new_class':False,'alters_bond_or_payout':False,
        **({'frostpine_field':True,'native_gameplay_tested':False} if frostpine_field else {}),
    },sort_keys=True)+'\n'
    return files


def export(proof,output,*,historical_replay=False,frostpine_field=False):
    # Local import avoids art/PNG dependencies in a pure gameplay compiler.
    from zipfile import ZipInfo, ZIP_DEFLATED
    files=content(proof,historical_replay=historical_replay,frostpine_field=frostpine_field)
    with ZipFile(output,'x') as z:
        for name,raw in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),raw,ZIP_DEFLATED)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--proof',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--historical-replay',action='store_true',help='Rebuild the immutable legacy review fixture only.')
    p.add_argument('--frostpine-field',action='store_true',help='Opt in to the verified Frostpine field scope instead of the court.')
    a=p.parse_args(); export(a.proof,a.output,historical_replay=a.historical_replay,frostpine_field=a.frostpine_field)
