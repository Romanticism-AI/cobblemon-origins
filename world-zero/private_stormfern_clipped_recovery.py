"""OFF Stormfern replacement: explicit Q3 recovery on exact deferred-wear bytes only."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json

from gathering_practice_candidate import SOURCE,fenced
from gathering_wear_candidate import EXPECTED_TOOL

BASE='4215de02b389fa4567aa7c8d536b332802d41768c4b5666753f6dd0e244384d6'
NS='origins_canonical_stormfern'
PREFIX=f'data/{NS}/function/'
PROOF='origins-private-stormfern-clipped-recovery.json'
WEAR='owrh_uses2'
RESULT='owxsf_result'
TRIGGER='owxsf_service'
Q_WEAR='owxsq_wear'
Q_DUE='owxsq_due'
CLOCK='#now owxsf_time'
WINDOW=100
MAX_TICK=2147483647-WINDOW
GATES=('owca_gate','owpa_gate','owxt_gate','owxsf_gate')

def call(k):return 'function '+NS+':'+k
def say(message):return 'tellraw @s '+json.dumps({'text':message})
def wrap(q):
    if q not in (1,2,3):raise ValueError('invalid exact Wrap grade')
    return f'minecraft:paper[custom_model_data=423241,custom_data~{{origins_craft:{{key:"stormfern_wrap",quality:{q}}}}}]'

def body():
    def needs(term):
        return f'execute unless {term} run return 0'
    def explain(term,note):
        # tellraw is a successful command. Never use its return value for
        # a boolean function: every denied condition must explicitly return 0.
        return [f'execute unless {term} run '+say(note),needs(term)]
    def quote(gain):
        return 'tellraw @s '+json.dumps([
            {'text':f'Use exactly one Q3 Stormfern Wrap to restore {gain} uses (back to 12). Its nominal excess {12-gain} will be unused. '},
            {'text':'[Confirm recovery]','color':'yellow','clickEvent':{'action':'run_command','value':'/trigger '+TRIGGER+' set 3'}},
        ])
    check=[
        needs(call('court')),
        needs('entity @s[type=minecraft:player,nbt={DeathTime:0s},scores={owz_entry_safe=..0}]'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        needs('score #zapdos owxw_gate matches 1'),
        needs('score @s owxw_r2 matches 4'),
        *explain('items entity @s weapon.mainhand '+EXPECTED_TOOL[2],'Hold your issued Stormkeeper Shears.'),
        *explain('items entity @s weapon.offhand '+wrap(3),'Hold one genuine Q3 Stormfern Wrap in the offhand.'),
        *explain(f'score @s {WEAR} matches 1..2','Emergency Q3 recovery is only for a one- or two-use remainder. Nothing spent.'),
    ]
    for grade in (1,2):
        check.extend([
            f'scoreboard players set @s {RESULT} -1',
            f'execute store result score @s {RESULT} run clear @s {wrap(grade)} 0',
            *explain(f'score @s {RESULT} matches 0','A normal Q1 or Q2 Wrap can already be used, or its count could not be confirmed. Nothing spent.'),
        ])
    forget=[f'scoreboard players reset @s {obj}' for obj in (Q_WEAR,Q_DUE)]
    clock_ok=f'score {CLOCK} matches 0..{MAX_TICK}'
    return {
        'check':[*check,'return 1'],
        'forget':forget,
        'reject_pending_closed':[
            call('service/clipped/forget'),
            f'scoreboard players set @s {TRIGGER} 0',
        ],
        'quote':[call('service/clipped/forget'),
            f'execute unless {call("service/clipped/check")} run return 0',
            needs(clock_ok),
            f'execute if score @s {WEAR} matches 1 run return run '+call('service/clipped/issue/1'),
            f'execute if score @s {WEAR} matches 2 run return run '+call('service/clipped/issue/2'),
            'return 0'],
        'apply':[
            f'execute if score @s {WEAR} matches 1 run return run '+call('service/clipped/commit/1'),
            f'execute if score @s {WEAR} matches 2 run return run '+call('service/clipped/commit/2'),
            call('service/clipped/forget'),
            say('Emergency Q3 recovery requires exactly one or two remaining uses. Nothing spent.'),
            'return 0',
        ],
        **{f'issue/{wear}':[
            f'execute unless {call("service/clipped/check")} run return 0',
            needs(f'score @s {WEAR} matches {wear}'),needs(clock_ok),
            f'scoreboard players set @s {RESULT} 0',
            f'execute store success score @s {RESULT} run '+quote(12-wear),
            needs(f'score @s {RESULT} matches 1'),
            f'scoreboard players operation @s {Q_DUE} = {CLOCK}',
            f'scoreboard players add @s {Q_DUE} {WINDOW}',
            f'scoreboard players set @s {Q_WEAR} {wear}',
            'return 1',
        ] for wear in (1,2)},
        **{f'valid/{wear}':[
            needs(clock_ok),needs(f'score @s {Q_WEAR} matches {wear}'),
            needs(f'score @s {WEAR} matches {wear}'),
            needs(f'score @s {Q_DUE} > {CLOCK}'),
            'return 1',
        ] for wear in (1,2)},
        **{f'commit/{wear}':[
            f'scoreboard players set @s {RESULT} 0',
            f'execute store result score @s {RESULT} run '+call(f'service/clipped/valid/{wear}'),
            call('service/clipped/forget'),
            *explain(f'score @s {RESULT} matches 1','Request a fresh emergency quote for your current tool wear. Nothing spent.'),
            f'execute unless {call("service/clipped/check")} run return 0',
            needs(f'score @s {WEAR} matches {wear}'),
            f'scoreboard players set @s {RESULT} 0',
            f'execute store success score @s {RESULT} run item modify entity @s weapon.offhand {NS}:consume_one',
            needs(f'score @s {RESULT} matches 1'),
            f'scoreboard players set @s {WEAR} 12',
            say(f'One Q3 Stormfern Wrap spent. Restored {12-wear} uses (now 12); nominal excess {wear} unused.'),
        ] for wear in (1,2)}
    }


def build(raw):
    if sha256(raw).hexdigest()!=BASE:
        raise ValueError('require the exact paired deferred-wear Stormfern source')
    out=fenced(raw)
    meta=json.loads(out['origins-deferred-gathering-wear-candidate.json'])
    if not (meta['private_only'] and meta['baseline_source']==SOURCE and meta['paid_debit']==3
            and meta['partial_cost']==0 and meta['default_harvest_gate_unchanged']):
        raise ValueError('expected private deferred proof')
    if json.loads(out[f'data/{NS}/item_modifier/consume_one.json'])!=[
            {'function':'minecraft:set_count','count':-1,'add':True}]:
        raise ValueError('expected exact one-item stack debit')
    dispatcher=PREFIX+'service/player.mcfunction'
    first=f'execute if score @s {TRIGGER} matches 1 run '+call('service/apply')+'\n'
    if not out[dispatcher].decode().startswith(first) or any(
            f' {TRIGGER} matches {i} '.encode() in v for i in (2,3) for k,v in out.items() if k.endswith('.mcfunction')):
        raise ValueError('unchanged default service or trigger input collision')
    hint=(f'execute if score @s {TRIGGER} matches 1 if score @s {WEAR} matches 1..2 '
          f'if items entity @s weapon.offhand {wrap(3)} if {call("court")} run '
          +say('For a stranded Q3 Wrap, use /trigger '+TRIGGER+' set 2 to see the private emergency repair quote.'))
    added=[
        hint,
        f'execute if score @s {TRIGGER} matches 2 run '+call('service/clipped/quote'),
        f'execute if score @s {TRIGGER} matches 3 run '+call('service/clipped/apply'),
    ]
    if b'scoreboard players set #armed owxsf_gate 0\n' not in out[PREFIX+'load.mcfunction']:
        raise ValueError('original load gate must remain off')
    out[dispatcher]=(first+'\n'.join(added)+'\n'+out[dispatcher].decode()[len(first):]).encode()
    load=PREFIX+'load.mcfunction'
    if any(obj.encode() in v for obj in (Q_WEAR,Q_DUE) for k,v in out.items() if k.endswith('.mcfunction')):
        raise ValueError('private quote objective collision')
    out[load]+=(''.join(f'scoreboard objectives add {obj} dummy\nscoreboard players reset * {obj}\n'
                       for obj in (Q_WEAR,Q_DUE))).encode()
    disarm=PREFIX+'operator/disarm.mcfunction'
    if not out[disarm].endswith(b'return 1\n'):
        raise ValueError('unexpected original disarm')
    out[disarm]=out[disarm][:-len(b'return 1\n')]+(
        ''.join(f'scoreboard players reset * {obj}\n' for obj in (Q_WEAR,Q_DUE))+'return 1\n').encode()
    tick=PREFIX+'tick.mcfunction'
    script=out[tick].decode()
    for gate in GATES:
        original=f'execute unless score #armed {gate} matches 1 run return 0\n'
        if script.count(original)!=1:
            raise ValueError('original gate dispatcher drift')
        # A numeric confirm already queued while off must not execute if a
        # common authority gate comes back on before the quote expires.
        deny=(f'execute unless score #armed {gate} matches 1 as @a[scores={{{TRIGGER}=2..3}}] run '
              +call('service/clipped/reject_pending_closed')+'\n')
        script=script.replace(original,deny+original)
    out[tick]=script.encode()
    new={PREFIX+'service/clipped/'+name+'.mcfunction':('\n'.join(lines)+'\n').encode() for name,lines in body().items()}
    new[PROOF]=(json.dumps({'source_deferred_stormfern_sha256':BASE,'private_only':True,'armed_by_default':False,
        'replace_not_coinstall':True,'quote_trigger':2,'confirm_trigger':3,
        'quote_expires_ticks':WINDOW,'quote_consumed_before_trial_guard_or_debit':True,
        'eligible_residual_uses':[1,2],'grade':3,'cap':12,'no_paid_lower_grade_held':True,
        'xp_material_or_reward_creation':False,'canonical_runtime_promotion':False},sort_keys=True)+'\n').encode()
    if out.keys() & new.keys():raise ValueError('candidate overlay member conflict')
    return out|new

def write(path,raw):
    files=build(raw)
    with ZipFile(path,'x') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return sha256(path.read_bytes()).hexdigest()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('exact_deferred_stormfern',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    print(write(a.out,a.exact_deferred_stormfern.read_bytes()))
