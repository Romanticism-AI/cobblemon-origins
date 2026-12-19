"""Compile an OFF Stillwing Legacy Guardian party-defense trial."""
from private_priest_aid import build as certified_court, PROOF
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

NS = 'origins_private_guard_link'
PREFIX = 'owgl_'
GATE = 'score #armed owgl_gate matches 1'
TALENT_GATE = 'score #talents owtal_gate matches 1'
CONSENT = 600
COOLDOWN = 240
PREEXISTING = 'data entity @s active_effects[{id:"minecraft:resistance"}]'

def build(proof, *, historical_replay=False):
    # Reuse only the certified exact geometry check. No Priest runtime dependency.
    certified_court(proof)
    files={}
    def fn(name,*commands):
        files[f'data/{NS}/function/{name}.mcfunction']='\n'.join(commands)+'\n'
    def js(path,value):
        files[path]=json.dumps(value,sort_keys=True)+'\n'
    def need(condition):
        return 'execute unless '+condition+' run return 0'
    def call(name):
        return f'function {NS}:{name}'
    def say(text):
        return 'tellraw @s '+json.dumps({'text':text})
    base=('score #armed owca_gate matches 1','score #armed owpa_gate matches 1',TALENT_GATE)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private Stillwing Guardian Guard Link (OFF)'}})
    for hook in ('load','tick'):
        js(f'data/minecraft/tags/function/{hook}.json',{'replace':False,'values':[NS+':'+hook]})
    js(f'data/{NS}/predicate/stance.json',{'condition':'minecraft:entity_properties','entity':'this',
        'predicate':{'flags':{'is_sneaking':True},'equipment':{'offhand':{'items':'minecraft:shield'}}}})
    js('origins-private-guard-link.json',{'arrival_proof_sha256':PROOF,'off_on_load':True,
        'class':6,'requires_preexisting_legacy_class':True,'talent':{'node':2,'branch':'A'},
        'court':[-1175.5,116,-501.5],'range':3,'duration_seconds':2,'amplifier':0,
        'consent_ticks':CONSENT,'cooldown_ticks':COOLDOWN,'progression_writes':False,
        'native_played':False,'approved_class_balance':False})
    blank=['scoreboard players set #armed owgl_gate 0',*(f'scoreboard players reset * {PREFIX}{o}' for o in
                                                       ('use','consent','ready','optleft','optdeath'))]
    fn('load',*(f'scoreboard objectives add {PREFIX}{o} dummy' for o in
                ('gate','consent','ready','optleft','optdeath','scratch','cool')),
       'scoreboard objectives add owgl_use trigger',
       'scoreboard objectives add owgl_leave minecraft.custom:minecraft.leave_game',
       'scoreboard objectives add owgl_death deathCount',*blank)
    fn('operator/arm',*(need(b) for b in base),need('dimension minecraft:overworld'),
       need('function origins_canonical_arrival:pad/articuno'),
       *blank,'scoreboard players set #armed owgl_gate 1','return 1')
    fn('operator/disarm',*blank,'return 1')
    fn('scope',need(GATE),*(need(b) for b in base),need('dimension minecraft:overworld'),
       need('entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},'
            'scores={owz_realm=1,owpa_home=1,owz_entry_safe=0},x=-1175.5,y=116,z=-501.5,distance=..2]'),
       need('function origins_canonical_class:eligible/starter_slot_1'),
       need('function origins_canonical_class:court'),'return 1')
    consent_phase=() if historical_replay else (
       'execute as @a[scores={owgl_use=2}] run scoreboard players reset @s owgl_consent',
       f'execute as @a[scores={{owgl_use=1}}] at @s run {call("volunteer")}')
    player_consent=(
       f'execute if score @s owgl_use matches 1 run {call("volunteer")}',
       'execute if score @s owgl_use matches 2 run scoreboard players reset @s owgl_consent',
    ) if historical_replay else ()
    pending_withdrawal=() if historical_replay else (
       'execute if score @s owgl_use matches 2 run return 0',)
    fn('tick',need(GATE),*(f'execute unless {b} run return run '+call('operator/disarm') for b in base),
       'scoreboard players remove @a[scores={owgl_consent=1..}] owgl_consent 1',
       'scoreboard players remove @a[scores={owgl_cool=1..}] owgl_cool 1',
       f'execute as @a at @s unless {call("scope")} run {call("clear")}',
       *consent_phase,
       f'execute as @a at @s if {call("scope")} run {call("player")}')
    fn('clear','scoreboard players reset @s owgl_use','scoreboard players reset @s owgl_consent')
    fn('player',need(call('scope')),*player_consent,
       f'execute if score @s owgl_use matches 3 run {call("cast")}',
       'scoreboard players set @s owgl_use 0','scoreboard players enable @s owgl_use')
    fn('volunteer',need(call('scope')),need('score @s owzp_class matches 1..5'),
       'scoreboard players add @s owgl_leave 0','scoreboard players add @s owgl_death 0',
       'scoreboard players operation @s owgl_optleft = @s owgl_leave',
       'scoreboard players operation @s owgl_optdeath = @s owgl_death',
       f'scoreboard players set @s owgl_consent {CONSENT}',
       say('You volunteered to receive Guard Link at Stillwing.'),'return 1')
    fn('recipient',need(call('scope')),need('score @s owzp_class matches 1..5'),*pending_withdrawal,
       need('score @s owgl_consent matches 1..'),need('score @s owgl_optleft = @s owgl_leave'),
       need('score @s owgl_optdeath = @s owgl_death'),
       f'execute if {PREEXISTING} run return 0','return 1')
    fn('caster',need(call('scope')),need('score @s owzp_class matches 6'),
       need('score @s owzp_lv matches 2..10'),need('function origins_canonical_talents:eligible'),
       need('score @s owzp_t2 matches 1'),need('predicate '+NS+':stance'),'return 1')
    fn('mark','scoreboard players set @s owgl_ready 1','scoreboard players add #eligible owgl_scratch 1')
    fn('apply',need(call('recipient')),
       'execute store success score #applied owgl_scratch run effect give @s minecraft:resistance 2 0 true',
       need('score #applied owgl_scratch matches 1'),
       'scoreboard players reset @s owgl_consent',
       say('A Guardian granted you two seconds of Resistance I.'),'return 1')
    fn('cast',need(call('caster')),'scoreboard players add @s owgl_cool 0',
       need('score @s owgl_cool matches 0'),
       'scoreboard players reset @a[scores={owgl_ready=1}] owgl_ready',
       'scoreboard players set #eligible owgl_scratch 0','scoreboard players set #applied owgl_scratch 0',
       f'execute as @a[distance=..3] at @s if {call("recipient")} run {call("mark")}',
       f'execute if score #eligible owgl_scratch matches 1 as @a[distance=..3,scores={{owgl_ready=1}}] at @s run {call("apply")}',
       'scoreboard players reset @a[scores={owgl_ready=1}] owgl_ready',
       'execute unless score #eligible owgl_scratch matches 1 run return run '+say('Guard Link needs exactly one nearby eligible volunteer without Resistance.'),
       need('score #applied owgl_scratch matches 1'),
       f'scoreboard players set @s owgl_cool {COOLDOWN}',
       say('Guard Link sent to the volunteer.'),'return 1')
    return files

def write(proof, output, *, historical_replay=False):
    files=build(proof,historical_replay=historical_replay)
    with ZipFile(output,'x') as z:
        for name,content in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,compress_type=ZIP_DEFLATED,compresslevel=9)

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('proof',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--historical-replay',action='store_true',
                     help='Reproduce the old pinned test fixture only; omits same-tick consent arbitration')
    a=cli.parse_args()
    write(a.proof,a.out,historical_replay=a.historical_replay)
