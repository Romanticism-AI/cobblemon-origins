"""Isolated one-shot consent for a private Stillwing Slowness cleanse; OFF by default."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from private_priest_aid import PROOF

NS = 'origins_private_priest_cleanse'
DEBUFF = 'minecraft:slowness'
CONSENT = 400
COOLDOWN = 160
TARGET_TAG = 'owpc.current_candidate'
LOOK_PREDICATE = {
    'condition':'minecraft:entity_properties', 'entity':'this',
    'predicate':{'type_specific':{'type':'minecraft:player','looking_at':{
        'type':'minecraft:player','nbt':'{Tags:['+json.dumps(TARGET_TAG)+']}'}}},
}


def build(proof, *, historical_replay=False):
    if sha256(proof.read_bytes()).hexdigest()!=PROOF:
        raise ValueError('exact reviewed Stillwing arrival court proof required')
    files = {}
    def function(name,*lines):
        files[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    def metadata(name,value):
        files[name]=json.dumps(value,sort_keys=True)+'\n'
    def run(name):
        return f'function {NS}:{name}'
    def require(test):
        return f'execute unless {test} run return 0'
    def text(message):
        return 'tellraw @s '+json.dumps({'text':message},ensure_ascii=False)

    metadata('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private Stillwing Cleansing Pulse (OFF)'}})
    for phase in ('load','tick'):
        metadata(f'data/minecraft/tags/function/{phase}.json',{'replace':False,'values':[NS+':'+phase]})
    metadata('origins-private-priest-cleanse.json',{
        'arrival_proof_sha256':PROOF,'default_off':True,'candidate_not_approved':True,
        'target_effect_only':DEBUFF,'self_target':False,'consent_is_separate_one_shot':True,'realm':'articuno',
        'court':[-1175.5,116,-501.5],'range':3,'max_consent_ticks':CONSENT,
        'cooldown_ticks':COOLDOWN,'area_cast':False,'native_bond_pvp_xp_reward':False,
        **({} if historical_replay else {'requires_native_visible_aim':True})})
    if not historical_replay:
        metadata(f'data/{NS}/predicate/visible_candidate.json',LOOK_PREDICATE)
    clear_target=f'tag @a[tag={TARGET_TAG}] remove {TARGET_TAG}'

    proof_gates=('score #armed owca_gate matches 1','score #armed owpa_gate matches 1')
    disarm=('scoreboard players set #armed owpc_gate 0',
            *(f'scoreboard players reset * owpc_{key}' for key in ('use','consent','ready','self','optleft','optdeath','seen')),
            *((clear_target,) if not historical_replay else ()))
    function('load',*(f'scoreboard objectives add owpc_{key} dummy'
                      for key in ('gate','consent','ready','self','optleft','optdeath','cool','result','seen')),
             'scoreboard objectives add owpc_use trigger',
             'scoreboard objectives add owpc_leave minecraft.custom:minecraft.leave_game',
             'scoreboard objectives add owpc_death deathCount',*disarm)
    function('operator/arm',*(require(g) for g in proof_gates),require('dimension minecraft:overworld'),
             require('function origins_canonical_arrival:pad/articuno'),
             'scoreboard players set #armed owpc_gate 1','return 1')
    function('operator/disarm',*disarm,'return 1')
    function('scope',require('score #armed owpc_gate matches 1'),*(require(g) for g in proof_gates),
             require('dimension minecraft:overworld'),
             require('entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},'
                     'scores={owz_realm=1,owpa_home=1,owz_entry_safe=0},x=-1175.5,y=116,z=-501.5,distance=..2]'),
             *(('execute if entity @s[nbt={Health:0.0f}] run return 0',) if not historical_replay else ()),
             require('function origins_canonical_class:eligible/starter_slot_1'),
             require('function origins_canonical_class:court'),'return 1')
    function('clear',*(f'scoreboard players reset @s owpc_{key}'
                        for key in ('use','consent','ready','optleft','optdeath')))
    function('tick',require('score #armed owpc_gate matches 1'),
             *(f'execute unless {g} run return run '+run('operator/disarm') for g in proof_gates),
             'scoreboard players remove @a[scores={owpc_consent=1..}] owpc_consent 1',
             'scoreboard players remove @a[scores={owpc_cool=1..}] owpc_cool 1',
             f'execute as @a at @s unless {run("scope")} run {run("clear")}',
             # Resolve all withdrawals in this tick before any cast in it.
             f'execute as @a[scores={{owpc_use=2}}] at @s if {run("scope")} run {run("withdraw")}',
             f'execute as @a[scores={{owpc_use=1}}] at @s if {run("scope")} run {run("volunteer")}',
             f'execute as @a[scores={{owpc_use=3}}] at @s if {run("scope")} run {run("cast")}',
             *(('scoreboard players reset * owpc_use',) if not historical_replay else ()),
             f'execute as @a at @s if {run("scope")} run {run("prompt")}')
    function('prompt',
             'execute unless score @s owpc_seen matches 1 run '+text(
              'Cleansing Pulse · Private Stillwing practice. /trigger owpc_use set 1 to opt in to one Slowness cleanse, set 2 to withdraw, set 3 for a Priest to cast.'
              + ('' if historical_replay else ' Aim at a visible consenting ally.')),
             'scoreboard players set @s owpc_seen 1','scoreboard players set @s owpc_use 0',
             'scoreboard players enable @s owpc_use')
    function('volunteer',require(run('scope')),
             'scoreboard players add @s owpc_leave 0','scoreboard players add @s owpc_death 0',
             'scoreboard players operation @s owpc_optleft = @s owpc_leave',
             'scoreboard players operation @s owpc_optdeath = @s owpc_death',
             f'scoreboard players set @s owpc_consent {CONSENT}',
             text('Opted in for one private Slowness cleanse.'),'return 1')
    function('withdraw','scoreboard players reset @s owpc_consent',
             text('Withdrew from the private Slowness cleanse.'),'return 1')
    function('recipient',require(run('scope')),
             'execute if score @s owpc_self matches 1 run return 0',
             require('score @s owpc_consent matches 1..'),require('score @s owpc_optleft = @s owpc_leave'),
             require('score @s owpc_optdeath = @s owpc_death'),
             require(f'data entity @s active_effects[{{id:"{DEBUFF}"}}]'),'return 1')
    function('pick','scoreboard players set @s owpc_ready 1','scoreboard players add #count owpc_result 1')
    if not historical_replay:
        # Only one exact nominee carries the marker during a single native
        # ray from the caster; remove it even when that ray fails.
        function('aimed','scoreboard players set #aimed owpc_result 0',
                 f'tag @s add {TARGET_TAG}',
                 f'execute as @a[scores={{owpc_self=1}},limit=1] at @s if predicate {NS}:visible_candidate '
                 'run scoreboard players set #aimed owpc_result 1',
                 f'tag @s remove {TARGET_TAG}',require('score #aimed owpc_result matches 1'),'return 1')
        function('nominate',require(run('aimed')),run('pick'))
    function('apply',require(run('recipient')),
             *((require(run('aimed')),) if not historical_replay else ()),
             f'execute store success score #effect owpc_result run effect clear @s {DEBUFF}',
             require('score #effect owpc_result matches 1'),
             'scoreboard players reset @s owpc_consent',text('The Priest cleared your Slowness.'),'return 1')
    cleanup='scoreboard players reset @a[scores={owpc_ready=1}] owpc_ready'
    clear_caster='scoreboard players reset @a[scores={owpc_self=1}] owpc_self'
    function('cast',require(run('scope')),
             'execute unless score @s owzp_class matches 5 run return run '+text('Only a Priest may cast Cleansing Pulse.'),
             'scoreboard players add @s owpc_cool 0',
             'execute unless score @s owpc_cool matches 0 run return run '+text('Cleansing Pulse is still recovering.'),
             cleanup,clear_caster,*((clear_target,) if not historical_replay else ()),
             'scoreboard players set @s owpc_self 1',
             'scoreboard players set #count owpc_result 0','scoreboard players set #effect owpc_result 0',
             f'execute as @a[distance=..3] at @s if {run("recipient")} run {run("pick" if historical_replay else "nominate")}',
             f'execute if score #count owpc_result matches 1 as @a[distance=..3,scores={{owpc_ready=1}}] at @s run {run("apply")}',
             cleanup,clear_caster,
             'execute if score #count owpc_result matches 0 run return run '+text(
                 'No consenting ally has Slowness nearby.' if historical_replay
                 else 'Aim at one visible, consenting ally with Slowness.'),
             'execute if score #count owpc_result matches 2.. run return run '+text('More than one consenting ally has Slowness. No cleanse was used.'),
             require('score #effect owpc_result matches 1'),f'scoreboard players set @s owpc_cool {COOLDOWN}',
             text('Cleansing Pulse removed Slowness from one ally.'),'return 1')
    return files


def write(proof,output,*,historical_replay=False):
    files = build(proof,historical_replay=historical_replay)  # no empty ZIP on rejected provenance
    with ZipFile(output,'x') as archive:
        for name,content in sorted(files.items()):
            archive.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,compress_type=ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('arrival_proof',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--historical-replay',action='store_true',
                   help='Reproduce the byte-pinned historical exercise only; has no aimed-selection guard.')
    args=p.parse_args()
    write(args.arrival_proof,args.out,historical_replay=args.historical_replay)
