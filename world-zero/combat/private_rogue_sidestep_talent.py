"""Optional native-distance Rogue Lv4 choice preserving original safety checks."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import json

from private_rogue_sidestep import (
 COOLDOWN,DIRECTIONS,NS,PROOF,SAMPLE_SPACING,START_RADIUS,STEP,SWEPT_HALF_WIDTH,build as base,
)

FLAG='owrs4_gate'
PICK='owrs4_pick'
SHORT=.625
SHORT_CD=55
LONG_CD=90
PREFIX=f'data/{NS}/function/'


def content(proof):
    files=base(proof)
    if not 0<SHORT<STEP or STEP+START_RADIUS+SWEPT_HALF_WIDTH>=1.5:
        raise ValueError('unsafe native lateral-travel scope')
    if any(round(x/SAMPLE_SPACING)*SAMPLE_SPACING!=x for x in (SHORT,STEP)):
        raise ValueError('lateral endpoint is absent from swept path checks')
    def fn(key,*lines):files[PREFIX+key+'.mcfunction']='\n'.join(lines)+'\n'
    def call(key):return f'function {NS}:{key}'
    def need(cond):return 'execute unless '+cond+' run return 0'
    def rewrite(key,old,new):
        target=PREFIX+key+'.mcfunction'
        if files[target].count(old)!=1:raise ValueError('unexpected original safe movement command: '+key)
        files[target]=files[target].replace(old,new,1)
    files[PREFIX+'load.mcfunction']+=(f'scoreboard objectives add {FLAG} dummy\n'
        f'scoreboard objectives add {PICK} dummy\nscoreboard players set #armed {FLAG} 0\n'
        f'scoreboard players reset * {PICK}\n')
    rewrite('operator/disarm','scoreboard players set #armed owst_gate 0',
        f'scoreboard players set #armed {FLAG} 0\nscoreboard players reset * {PICK}\n'
        'scoreboard players set #armed owst_gate 0')
    fn('talent4/arm',need('score #armed owst_gate matches 1'),need('score #talents owtal_gate matches 1'),
       need('dimension minecraft:overworld'),need('function origins_canonical_arrival:pad/articuno'),
       f'scoreboard players set #armed {FLAG} 1','return 1')
    fn('talent4/disarm',f'scoreboard players set #armed {FLAG} 0',
       f'scoreboard players reset * {PICK}','return 1')
    fn('talent4/select',f'scoreboard players set @s {PICK} 0',need(f'score #armed {FLAG} matches 1'),
       need(call('scope')),need('score @s owzp_class matches 2'),need('score @s owzp_lv matches 4..10'),
       need('function origins_canonical_talents:eligible'),need('score @s owzp_t4 matches 1..2'),
       f'scoreboard players operation @s {PICK} = @s owzp_t4','return 1')
    for side,sign in DIRECTIONS.items():
        original='cast/'+side; route='path/'+side; short='talent4/short/'+side
        old=files[PREFIX+route+'.mcfunction'].splitlines()
        literal_path=[f'execute positioned ^{sign*i*SAMPLE_SPACING if i else 0:g} ^ ^ unless {call("body")} run return 0'
                      for i in range(round(STEP/SAMPLE_SPACING)+1)]
        if old!=literal_path+['return 1']:
            raise ValueError('the known lateral swept-body sampler changed')
        fn(short,*literal_path[:round(SHORT/SAMPLE_SPACING)+1],'return 1')
        old_path=f'execute rotated ~ 0 anchored feet unless {call(route)} run return run tellraw'
        # Separate branch dispatcher preserves the original path and native
        # collision proofs. A negative result has no cooldown or movement.
        rewrite(original,old_path,
            call('talent4/select')+'\n'+f'execute if score @s {PICK} matches 1 run return run '+call('talent4/move/'+side)+'\n'+old_path)
        rewrite(original,need('score @s owst_move matches 1'),
            f'execute unless score @s owst_move matches 1 run scoreboard players set @s {PICK} 0\n'+
            need('score @s owst_move matches 1'))
        rewrite(original,f'scoreboard players set @s owst_cd {COOLDOWN}',
            f'scoreboard players set @s owst_cd {COOLDOWN}\nexecute if score @s {PICK} matches 2 run '
            f'scoreboard players set @s owst_cd {LONG_CD}\nscoreboard players set @s {PICK} 0')
        fn('talent4/move/'+side,need(call('scope')),need(f'score #armed {FLAG} matches 1'),
           need('function origins_canonical_talents:eligible'),need('score @s owzp_class matches 2'),
           need('score @s owzp_lv matches 4..10'),need('score @s owzp_t4 matches 1'),
           need(f'score @s {PICK} matches 1'),need('score @s owst_cd matches 0'),
           f'scoreboard players set @s {PICK} 0',
           f'execute rotated ~ 0 anchored feet unless {call(short)} run return run '
           'tellraw @s {"text":"Shortstep blocked: solid ground and clear swept space are required."}',
           'scoreboard players set @s owst_move 0',
           f'execute rotated ~ 0 anchored feet positioned ^{sign*SHORT:g} ^ ^ '
           'store success score @s owst_move run teleport @s ~ ~ ~',
           need('score @s owst_move matches 1'),
           'scoreboard players set @s owst_hundredths 63',
           f'scoreboard players set @s owst_cd {SHORT_CD}',
           'tellraw @s {"text":"Shortstep Drill · 0.625 blocks."}','return 1')
    files['origins-private-rogue-sidestep-talent.json']=json.dumps({
        'default_off':True,'scope':'private exact Stillwing training court only','source_proof':PROOF,
        'talent_level':4,'replaces_original':True,'native_tested':False,'balance_approved':False,
        'A':{'name':'Shortstep','step':SHORT,'cooldown':SHORT_CD},
        'B':{'name':'Longstep','step':STEP,'cooldown':LONG_CD},
        'plain':{'step':STEP,'cooldown':COOLDOWN},
        'no_bond_damage_invulnerability_experience':True
    },sort_keys=True)+'\n'
    return files


def export(proof,out):
    files=content(proof)
    with ZipFile(out,'x') as z:
        for name,contents in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),contents,compress_type=ZIP_DEFLATED)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();export(a.proof,a.output)
