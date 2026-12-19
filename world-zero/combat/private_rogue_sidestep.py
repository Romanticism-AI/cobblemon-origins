"""Private Stillwing Rogue movement exercise, never the approved combat kit."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

NS = 'origins_private_rogue_sidestep'
PROOF = '3d3a3cb2f405d6c983b935a2a328b9cbfe88d4619c9c22c98e3a4b964ab52317'
CENTER = (-1175.5,116,-501.5)
START_RADIUS = .12
STEP = 1.0
SAMPLE_SPACING = .125
PLAYER_HALF_WIDTH = .30
SWEPT_HALF_WIDTH = .37
COOLDOWN = 100
DIRECTIONS = {'left':1,'right':-1}


def build(proof, *, frostpine_field=False):
    raw = proof.read_bytes()
    if sha256(raw).hexdigest()!=PROOF:
        raise ValueError('exact reviewed Stillwing arrival proof required')
    articuno = json.loads(raw)['realms']['articuno']
    expected = [[x,115,z,'polished_andesite'] for x in (-1177,-1176,-1175)
                for z in (-503,-502,-501)]
    if articuno['pad']!=expected or articuno['anchor']!=[-1176,116,-502]:
        raise ValueError('court ground identity changed')
    if not (SWEPT_HALF_WIDTH >= PLAYER_HALF_WIDTH+SAMPLE_SPACING/2
            and STEP+START_RADIUS+SWEPT_HALF_WIDTH<1.5):
        raise ValueError('swept footprint no longer fits the reviewed 3x3 court')
    center=(-1294.5,105,-446.5) if frostpine_field else CENTER
    floor='andesite' if frostpine_field else 'polished_andesite'
    site='Frostpine' if frostpine_field else 'Stillwing'
    x,y,z=center
    world_guard=['function origins_canonical_drills:world'] if frostpine_field else []
    geometry='function origins_canonical_drills:geometry/witness' if frostpine_field else 'function origins_canonical_arrival:pad/articuno'
    files={}
    def fn(name,*lines):
        files[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    def js(name,obj):
        files[name]=json.dumps(obj,sort_keys=True)+'\n'
    def call(name):
        return f'function {NS}:{name}'
    def require(condition):
        return f'execute unless {condition} run return 0'
    def message(text):
        return 'tellraw @s '+json.dumps({'text':text},ensure_ascii=False)

    js('pack.mcmeta',{'pack':{'pack_format':48,'description':f'Private {site} Rogue Sidestep (OFF)'}})
    for name in ('load','tick'):
        js(f'data/minecraft/tags/function/{name}.json',{'replace':False,'values':[NS+':'+name]})
    js('origins-private-rogue-sidestep.json',{
        'court_arrival_sha256':PROOF,'default_off':True,'role':'Rogue','is_approved_combat_kit':False,
        'center':center,'start_radius':START_RADIUS,'movement_blocks':STEP,'directions':DIRECTIONS,
        'sample_spacing':SAMPLE_SPACING,'swept_half_width':SWEPT_HALF_WIDTH,'cooldown_ticks':COOLDOWN,
        'bond_damage_invulnerability_xp':False,**({'frostpine_field':True} if frostpine_field else {})})
    base=['score #armed owca_gate matches 1','score #armed owpa_gate matches 1']
    blank=['scoreboard players set #armed owst_gate 0','scoreboard players reset * owst_use']
    fn('load',*(f'scoreboard objectives add owst_{n} dummy' for n in ('gate','cd','move','hundredths','seen')),
       'scoreboard objectives add owst_use trigger',*blank)
    fn('operator/arm',*(require(b) for b in base),require('dimension minecraft:overworld'),
       *(require(g) for g in world_guard),require(geometry),
       'scoreboard players set #armed owst_gate 1','return 1')
    fn('operator/disarm',*blank,'return 1')
    fn('scope',require('score #armed owst_gate matches 1'),*(require(b) for b in [*base,*world_guard]),
       require('dimension minecraft:overworld'),
       require('entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},'
               'scores={owz_realm=1,owpa_home=1,owz_entry_safe=0},'
               f'x={x:g},y={y:g},z={z:g},distance=..{START_RADIUS:g}]'),
       require('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
    fn('tick',require('score #armed owst_gate matches 1'),
       *(f'execute unless {b} run return run '+call('operator/disarm') for b in base),
       'scoreboard players remove @a[scores={owst_cd=1..}] owst_cd 1',
       f'execute as @a at @s unless {call("scope")} run scoreboard players reset @s owst_use',
       f'execute as @a at @s if {call("scope")} run {call("player")}')
    fn('player',require(call('scope')),
       'execute unless score @s owst_seen matches 1 run '+message(
           'Sidestep Drill · /trigger owst_use set 1 for left, or set 2 for right.'),
       'scoreboard players set @s owst_seen 1',
       f'execute if score @s owst_use matches 1 run {call("cast/left")}',
       f'execute if score @s owst_use matches 2 run {call("cast/right")}',
       f'execute if score @s owst_use matches 3 run {call("status")}',
       'scoreboard players set @s owst_use 0','scoreboard players enable @s owst_use')
    fn('status',require(call('scope')),'scoreboard players add @s owst_cd 0',
       'scoreboard players add @s owst_hundredths 0',
       'tellraw @s '+json.dumps(['Last Sidestep (hundredths of a block): ',
           {'score':{'name':'@s','objective':'owst_hundredths'}},' · Cooldown (ticks): ',
           {'score':{'name':'@s','objective':'owst_cd'}}]))
    fn('column',require('loaded ~ ~ ~'),require(f'block ~ ~-0.1 ~ minecraft:{floor}'),
       *(require(f'block ~ ~{h} ~ minecraft:air') for h in ('','1','1.8')),'return 1')
    corners=[(x,z) for x in (-SWEPT_HALF_WIDTH,SWEPT_HALF_WIDTH) for z in (-SWEPT_HALF_WIDTH,SWEPT_HALF_WIDTH)]
    fn('body',require(call('column')),
       *(f'execute positioned ~{x:g} ~ ~{z:g} unless {call("column")} run return 0' for x,z in corners),
       'return 1')
    for side,sign in DIRECTIONS.items():
        stride = f'{STEP*sign:g}'
        fn('path/'+side,*(f'execute positioned ^{(sign*i*SAMPLE_SPACING if i else 0):g} ^ ^ unless {call("body")} run return 0'
                           for i in range(round(STEP/SAMPLE_SPACING)+1)),'return 1')
        fn('cast/'+side,require(call('scope')),
           'execute unless score @s owzp_class matches 2 run return run '+message('Only a Rogue can use Sidestep Drill.'),
           'scoreboard players add @s owst_cd 0',
           'execute unless score @s owst_cd matches 0 run return run '+message('Sidestep Drill is still recovering.'),
           f'execute rotated ~ 0 anchored feet unless {call("path/"+side)} run return run '+
             message('Sidestep blocked: solid ground and clear swept space are required.'),
           'scoreboard players set @s owst_move 0',
           f'execute rotated ~ 0 anchored feet positioned ^{stride} ^ ^ store success score @s owst_move run teleport @s ~ ~ ~',
           require('score @s owst_move matches 1'),
           f'scoreboard players set @s owst_hundredths {round(STEP*100)}',
           f'scoreboard players set @s owst_cd {COOLDOWN}',
           message(f'Sidestep Drill · {STEP:g} block {side}.'),'return 1')
    return files


def write(proof,out,*,frostpine_field=False):
    with ZipFile(out,'x') as archive:
        for name, body in sorted(build(proof,frostpine_field=frostpine_field).items()):
            archive.writestr(ZipInfo(name,(2026,1,1,0,0,0)),body,compress_type=ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('proof',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--frostpine-field',action='store_true')
    args=cli.parse_args()
    write(args.proof,args.out,frostpine_field=args.frostpine_field)
