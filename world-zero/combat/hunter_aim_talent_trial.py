"""Optional L2 Hunter tradeoff on the exact baked native training lane only."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from canonical_drills import NS, build, verify

GATE='owhat_gate'
BRANCH='owhat_pick'
ACTIVE=f'score #armed {GATE} matches 1'
ROOT=f'data/{NS}/function/'
POWER=5
RECOVERY=150


def candidate(proof,job):
    digest=sha256(proof.read_bytes()).hexdigest()
    files=build(verify(proof,job),digest)

    def name(key):return ROOT+key+'.mcfunction'
    def fn(key,*lines):files[name(key)]='\n'.join(lines)+'\n'
    def need(rule):return 'execute unless '+rule+' run return 0'
    def call(key):return f'function {NS}:{key}'
    def rewrite(key,old,new):
        path=name(key)
        if files[path].count(old)!=1:raise ValueError('Native Hunter drill command or target changed: '+key)
        files[path]=files[path].replace(old,new,1)

    files[name('load')]+=(f'scoreboard objectives add {GATE} dummy\n'
                          f'scoreboard objectives add {BRANCH} dummy\n'
                          f'scoreboard players set #armed {GATE} 0\n'
                          f'scoreboard players reset * {BRANCH}\n')
    rewrite('operator/disarm','scoreboard players set #armed owad_gate 0',
            f'scoreboard players set #armed {GATE} 0\nscoreboard players set #armed owad_gate 0')
    # The scope is rechecked independently on current role, world and valid point ledger.
    fn('hunter_talent/arm',need('score #armed owad_gate matches 1'),need('score #baked owad_gate matches 1'),
       need('score #talents owtal_gate matches 1'),need(call('geometry/witness')),
       f'scoreboard players set #armed {GATE} 1','return 1')
    fn('hunter_talent/disarm',f'scoreboard players set #armed {GATE} 0',
       f'scoreboard players reset * {BRANCH}','return 1')
    fn('hunter_talent/eligible',need(ACTIVE),need('score #baked owad_gate matches 1'),need(call('session')),
       need('score @s owzp_class matches 3'),need('score @s owzp_lv matches 2..10'),
       need('function origins_canonical_talents:eligible'),'return 1')
    fn('hunter_talent/select',f'scoreboard players set @s {BRANCH} 0',need(call('bound_cast')),
       need(call('hunter_talent/eligible')),
       f'execute if score @s owzp_t2 matches 1..2 run scoreboard players operation @s {BRANCH} = @s owzp_t2')

    base_trace='execute anchored eyes positioned ^ ^ ^0.5 anchored feet run '+call('trace')
    rewrite('role/3',base_trace,'\n'.join([
        call('hunter_talent/select'),
        f'execute if score @s {BRANCH} matches 1 run scoreboard players set @s owad_power {POWER}',
        base_trace,
        f'execute if score @s {BRANCH} matches 2 if score @s owad_hit matches 1 run '
            f'scoreboard players set @s owad_cool {RECOVERY}',
        f'scoreboard players set @s {BRANCH} 0',
        'scoreboard players set @s owad_power 4',
    ]))
    # Reuse exactly the native aimed target from stock damage, never make a new
    # selector. impact has already checked fixed coordinates, line and min range.
    impact=files[name('impact')]
    original=[line for line in impact.splitlines() if 'owad_power matches 4 ' in line]
    if len(original)!=1 or 'owad.frostpine_dummy' not in original[0] or 'minecraft:husk' not in original[0]:
        raise ValueError('Expected one already scoped stock impact target')
    old=original[0]
    rule=old.replace('owad_power matches 4 ',f'owad_power matches {POWER} '
                   f'if score @s {BRANCH} matches 1 if score @s owzp_class matches 3 ',1)
    rule=rule.replace(' 4 minecraft:player_attack by @s',f' {POWER} minecraft:player_attack by @s',1)
    if f' {POWER} minecraft:player_attack by @s' not in rule:raise ValueError('stock native damage changed')
    rewrite('impact',old,old+'\n'+rule)

    files['origins-hunter-aim-talent-trial.json']=json.dumps({
        'private_only':True,'default_armed':False,'replaces_canonical_drills':True,
        'coinstall_with_front_guard_or_base':False,'no_stats_points_xp_or_bond':True,
        'proof_sha256':digest,'costs_are_an_experimental_fixture_not_alpha_balance':True,
        'normal':{'damage':4,'recovery':180},
        'A':{'name':'Piercing Aim','damage':POWER,'recovery':180},
        'B':{'name':'Measured Recovery','damage':4,'recovery_on_hit':RECOVERY,
             'recovery_on_miss':180},
        'native_tests_complete':False
    },sort_keys=True)+'\n'
    return files


def export(out,proof,job):
    files=candidate(proof,job)
    with ZipFile(out,'x') as pack:
        for path,data in sorted(files.items()):
            pack.writestr(ZipInfo(path,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('proof','job','out'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    export(a.out,a.proof,a.job)
