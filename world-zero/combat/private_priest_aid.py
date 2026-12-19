"""Private voluntary Priest support exercise, not an approved class kit."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

NS = 'origins_private_priest_aid'
PROOF = '3d3a3cb2f405d6c983b935a2a328b9cbfe88d4619c9c22c98e3a4b964ab52317'
COOLDOWN = 200
CONSENT = 600


def build(proof, *, historical_replay=False, frostpine_field=False):
    if sha256(proof.read_bytes()).hexdigest() != PROOF:
        raise ValueError('exact reviewed Stillwing arrival court proof required')
    if frostpine_field and historical_replay:
        raise ValueError('field scope cannot use historical input ordering')
    files = {}
    def fn(name, *lines):
        files[f'data/{NS}/function/{name}.mcfunction'] = '\n'.join(lines)+'\n'
    def js(name, obj):
        files[name] = json.dumps(obj,sort_keys=True)+'\n'
    def call(name):
        return f'function {NS}:{name}'
    def require(condition):
        return f'execute unless {condition} run return 0'
    def say(message):
        return 'tellraw @s '+json.dumps({'text':message},ensure_ascii=False)

    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private Stillwing voluntary Priest aid (OFF)'}})
    for name in ('load','tick'):
        js(f'data/minecraft/tags/function/{name}.json',{'replace':False,'values':[NS+':'+name]})
    js('origins-private-priest-aid.json',{
        'arrival_proof_sha256':PROOF,'default_off':True,'approved_combat_kit':False,
        'court':[-1175.5,116,-501.5],'recipient_range':3,'max_consent_ticks':CONSENT,
        'cooldown_ticks':COOLDOWN,'vanilla_instant_health_amplifier':0,
        'bond_xp_rewards':False,'requires_unique_current_wounded_consent':True})
    if frostpine_field:
        js('origins-private-priest-aid.json',{
            'default_off':True,'approved_combat_kit':False,'frostpine_field':True,
            'geometry_prerequisite':'origins_canonical_drills:geometry/witness',
            'recipient_range':3,'max_consent_ticks':CONSENT,'cooldown_ticks':COOLDOWN,
            'vanilla_instant_health_amplifier':0,'bond_xp_rewards':False,
            'requires_unique_current_wounded_consent':True})
    region = ('x=-1294.5,y=105,z=-446.5,distance=..1.35' if frostpine_field
              else 'x=-1175.5,y=116,z=-501.5,distance=..2')
    geometry = (['function origins_canonical_drills:world','function origins_canonical_drills:geometry/witness']
                if frostpine_field else ['function origins_canonical_arrival:pad/articuno'])
    site = 'Frostpine' if frostpine_field else 'Stillwing'
    place = 'field lane' if frostpine_field else 'court'

    blank = ['scoreboard players set #armed owpy_gate 0',
             *(f'scoreboard players reset * owpy_{o}' for o in ('use','consent','ready','optleft','optdeath'))]
    base = ['score #armed owca_gate matches 1','score #armed owpa_gate matches 1']
    fn('load',*(f'scoreboard objectives add owpy_{o} dummy' for o in
                 ('gate','consent','optleft','optdeath','ready','hp','max','cool','ok','seen')),
       'scoreboard objectives add owpy_use trigger',
       'scoreboard objectives add owpy_leave minecraft.custom:minecraft.leave_game',
       'scoreboard objectives add owpy_death deathCount',*blank)
    fn('operator/arm',*(require(b) for b in base),require('dimension minecraft:overworld'),
       *(require(g) for g in geometry),
       'scoreboard players set #armed owpy_gate 1','return 1')
    fn('operator/disarm',*blank,'return 1')
    fn('scope',require('score #armed owpy_gate matches 1'),*(require(b) for b in base),
       require('dimension minecraft:overworld'),
       require('entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},'
               'scores={owz_realm=1,owpa_home=1,owz_entry_safe=0},'+region+']'),
       require('function origins_canonical_class:eligible/starter_slot_1'),
       *(require(g) for g in ([geometry[0]] if frostpine_field else ['function origins_canonical_class:court'])),
       *([require('loaded ~ ~ ~'),require('block ~ ~ ~ minecraft:air'),
          require('block ~ ~1 ~ minecraft:air'),
          'execute if block ~ ~-1 ~ minecraft:air run return 0'] if frostpine_field else []),
       'return 1')
    fn('tick',require('score #armed owpy_gate matches 1'),
       *(f'execute unless {b} run return run '+call('operator/disarm') for b in base),
       'scoreboard players remove @a[scores={owpy_consent=1..}] owpy_consent 1',
       'scoreboard players remove @a[scores={owpy_cool=1..}] owpy_cool 1',
       f'execute as @a at @s unless {call("scope")} run {call("clear")}',
       f'execute as @a at @s if {call("scope")} run {call("player")}')
    if not historical_replay:
        # Batch requests by phase rather than by actor. An already queued withdrawal
        # has priority even when the caster joined before the target.
        fn('tick',require('score #armed owpy_gate matches 1'),
           *(f'execute unless {b} run return run '+call('operator/disarm') for b in base),
           'scoreboard players remove @a[scores={owpy_consent=1..}] owpy_consent 1',
           'scoreboard players remove @a[scores={owpy_cool=1..}] owpy_cool 1',
           f'execute as @a at @s unless {call("scope")} run {call("clear")}',
           *(f'execute as @a[scores={{owpy_use={code}}}] at @s if {call("scope")} run {call(action)}'
             for code, action in ((2,'withdraw'),(1,'volunteer'),(3,'cast'))),
           f'execute as @a at @s if {call("scope")} run {call("player")}')
    fn('clear','scoreboard players reset @s owpy_use','scoreboard players reset @s owpy_consent')
    fn('nonpriest',require('score @s owzp_class matches 1..6'),
       'execute if score @s owzp_class matches 5 run return 0','return 1')
    fn('player',require(call('scope')),
       'execute unless score @s owpy_seen matches 1 run '+say(f'{site} private aid: /trigger owpy_use set 1 to volunteer for aid (non-Priest), set 2 to withdraw, or set 3 to aid (Priest).'),
       'scoreboard players set @s owpy_seen 1',
       *((f'execute if score @s owpy_use matches {code} run {call(action)}'
          for code, action in ((1,'volunteer'),(2,'withdraw'),(3,'cast'))) if historical_replay else ()),
       'scoreboard players set @s owpy_use 0','scoreboard players enable @s owpy_use')
    fn('volunteer',require(call('scope')),
       f'execute unless {call("nonpriest")} run return run '+say('This exercise only accepts non-Priest recipients.'),
       'scoreboard players add @s owpy_leave 0','scoreboard players add @s owpy_death 0',
       'scoreboard players operation @s owpy_optleft = @s owpy_leave',
       'scoreboard players operation @s owpy_optdeath = @s owpy_death',
       f'scoreboard players set @s owpy_consent {CONSENT}',
       say(f'Volunteered to receive private Priest aid at this {place}.'),'return 1')
    fn('withdraw','scoreboard players reset @s owpy_consent',say('Withdrew from private Priest aid.'),'return 1')

    fn('recipient',require(call('scope')),require(call('nonpriest')),
       *(() if historical_replay else ('execute if score @s owpy_use matches 2 run return 0',)),
       require('score @s owpy_consent matches 1..'),require('score @s owpy_optleft = @s owpy_leave'),
       require('score @s owpy_optdeath = @s owpy_death'),
       'scoreboard players set @s owpy_hp 0','scoreboard players set @s owpy_max 0',
       'execute store result score @s owpy_hp run data get entity @s Health 100',
       'execute store result score @s owpy_max run attribute @s minecraft:generic.max_health get 100',
       require('score @s owpy_hp matches 1..'),require('score @s owpy_hp < @s owpy_max'),'return 1')
    fn('mark','scoreboard players set @s owpy_ready 1','scoreboard players add #eligible owpy_ok 1')
    fn('apply',require(call('recipient')),
       'execute store success score #effect owpy_ok run effect give @s minecraft:instant_health 1 0 true',
       'execute if score #effect owpy_ok matches 1 run '+say('A Priest sent you aid.'))
    fn('cast',require(call('scope')),
       *([require(geometry[1])] if frostpine_field else []),
       'execute unless score @s owzp_class matches 5 run return run '+say('Only a Priest can send aid in this exercise.'),
       'scoreboard players add @s owpy_cool 0',
       'execute unless score @s owpy_cool matches 0 run return run '+say('Private Priest aid is still recovering.'),
       'scoreboard players reset @a[scores={owpy_ready=1}] owpy_ready',
       'scoreboard players set #eligible owpy_ok 0','scoreboard players set #effect owpy_ok 0',
       f'execute as @a[distance=..3] at @s if {call("recipient")} run {call("mark")}',
       f'execute if score #eligible owpy_ok matches 1 as @a[distance=..3,scores={{owpy_ready=1}}] at @s run {call("apply")}',
       'scoreboard players reset @a[scores={owpy_ready=1}] owpy_ready',
       'execute if score #eligible owpy_ok matches 0 run return run '+say('No wounded volunteer is eligible nearby.'),
       'execute if score #eligible owpy_ok matches 2.. run return run '+say('More than one wounded volunteer is eligible. No aid was used.'),
       require('score #effect owpy_ok matches 1'),
       f'scoreboard players set @s owpy_cool {COOLDOWN}',
       say('Private Priest aid sent.'),'return 1')
    return files


def write(proof, output, *, frostpine_field=False):
    with ZipFile(output,'x') as archive:
        for name, content in sorted(build(proof,frostpine_field=frostpine_field).items()):
            archive.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,compress_type=ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('arrival_proof',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--frostpine-field',action='store_true')
    args=cli.parse_args()
    write(args.arrival_proof,args.out,frostpine_field=args.frostpine_field)
