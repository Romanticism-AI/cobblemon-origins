"""Single explicitly requested native Frostpine specimen, in a disposable world only."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from canonical_field_signs import materialize
from continental_hunt import TRIAL, compile_inputs, read
from wildlife_bridge import CODES, FLOOR, export
from canonical_tool_issue import TAGS as TOOL_ISSUED_TAGS

NS = 'origins_frostpine_pilot'
STAND = (-1294, 105, -455)
REALMS = {code: name.lower() for name, code in CODES.items()}
OBJECTIVES = {'owhe_gate': 'dummy', 'owhe_spent': 'dummy', 'owhe_result': 'dummy', 'owhe_request': 'trigger'}


def point(p):
    return ' '.join(str(v) for v in p)


def verify(catalog, routes, hunts):
    source,_ = compile_inputs(catalog,routes,hunts)
    frostpine = source['sites'][0]
    if (frostpine['pokemon_id'] != 'cobblemon:swinub' or frostpine['realm'] != 'articuno'
            or frostpine['status'] != 'warning_only_private_trial_not_installed'
            or tuple(source['articuno_trial_feet']) != TRIAL or STAND not in frostpine['candidate_feet']):
        raise ValueError('Wrong private Frostpine source identity')
    blocks = materialize(json.loads(read(hunts/'Frostpine-Hollow-Sparse-Job.json',frostpine['sparse_job_sha256'])))
    x,y,z = TRIAL
    pads = [(i,y,k) for i in range(x-1,x+2) for k in range(z-1,z+2)]
    pins = []
    for i,j,k in [STAND,*pads]:
        floor = blocks.get((i,j-1,k))
        if floor not in FLOOR or any((i,j+dy,k) in blocks for dy in range(3)):
            raise ValueError('Proposed pilot footing changed')
        pins.append([i,j,k,floor])
    return {'catalog_sha256':source['catalog_sha256'], 'habitat_sha256':frostpine['sparse_job_sha256'],
            'coordinates_verified':True, 'pins':pins}


def build(proof, *, stand=STAND, trial=TRIAL, species="swinub", level=3, extra_floor=(), realm=1):
    if type(realm) is not int or realm not in REALMS:
        raise ValueError('Expected a reviewed hunt realm')
    local = TOOL_ISSUED_TAGS[REALMS[realm]]
    actor = (f'gamemode=adventure,tag=owxt.issued,tag={local},tag=owhe.opt_in,'
             f'scores={{owz_entry_safe=..0,owz_realm={realm}}}')
    if [tuple(p[:3]) for p in proof['pins']] != [stand,*[(i,trial[1],k) for i in range(trial[0]-1,trial[0]+2)
                                                         for k in range(trial[2]-1,trial[2]+2)]]:
        raise ValueError('Wrong fixed footing sequence')
    if any(p[3] not in FLOOR and p[3] not in extra_floor for p in proof['pins']):
        raise ValueError('Invalid floor')
    out={}
    def js(n,v):out[n]=json.dumps(v,ensure_ascii=False,sort_keys=True)+'\n'
    def fn(n,*l):out[f'data/{NS}/function/{n}.mcfunction']='\n'.join(l)+'\n'
    def guard(condition):return f'execute unless {condition} run return 0'
    def say(s):return 'tellraw @s '+json.dumps({'text':s})
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private Frostpine native pilot, OFF'}})
    for hook in ('load','tick'):
        js(f'data/minecraft/tags/function/{hook}.json',{'values':[f'{NS}:{hook}']})
    js('origins-frostpine-pilot-proof.json',dict(proof,default_off=True,verified_native_player=False))
    off=('scoreboard players set #pilot owhe_gate 0','scoreboard players reset * owhe_request')
    fn('load',*(f'scoreboard objectives add {n} {t}' for n,t in OBJECTIVES.items()),
       'scoreboard players add #pilot owhe_spent 0','scoreboard players add #pilot owhe_result 0',*off)
    fn('operator/arm',guard('score #armed owca_gate matches 1'),guard('score #pilot owhe_spent matches 0'),
       'scoreboard players set #pilot owhe_gate 1','return 1')
    fn('operator/disarm',*off,'return 1')
    ready=[guard('score #armed owca_gate matches 1'),guard('score #pilot owhe_gate matches 1'),
           guard('score #pilot owhe_spent matches 0')]
    fn('tick',guard('score #pilot owhe_gate matches 1'),
       f'execute unless score #armed owca_gate matches 1 run return run function {NS}:operator/disarm',
       f'execute as @a[{actor}] at @s run function {NS}:player',
       'scoreboard players reset @a[scores={owhe_request=1..}] owhe_request',
       'scoreboard players reset @a[scores={owhe_request=..-1}] owhe_request')
    x,y,z=stand
    def footprint(pins):
        for a,b,c,floor in pins:
            yield guard(f'loaded {a} {b} {c}')
            yield guard(f'block {a} {b-1} {c} minecraft:{floor}')
            for dy in range(3):yield guard(f'block {a} {b+dy} {c} minecraft:air')
    fn('eligible',*ready,guard('dimension minecraft:overworld'),guard(f'entity @s[{actor},x={x+.5},y={y},z={z+.5},distance=..1.25]'),
       guard('entity @s[nbt={DeathTime:0s}]'),
       'execute if entity @s[nbt={Health:0.0f}] run return 0',*footprint(proof['pins'][:1]),'return 1')
    fn('player',guard(f'function {NS}:eligible'),
       'execute unless entity @s[tag=owhe.hint] run '+say('Frostpine field pilot. /trigger owhe_request to request one observed visit.'),
       'tag @s add owhe.hint',
       f'execute if score @s owhe_request matches 1 run function {NS}:request',
       guard('score #pilot owhe_spent matches 0'),
       'scoreboard players set @s owhe_request 0','scoreboard players enable @s owhe_request')
    x,y,z=trial
    fn('request',guard(f'function {NS}:eligible'),
       guard('score @s owhe_request matches 1'),
       f'execute positioned {x+.5} {y} {z+.5} run return run function {NS}:bed')
    exactly='type=cobblemon:pokemon,distance=..1.4,nbt={Pokemon:{Species:"cobblemon:'+species+'",PokemonData:["uncatchable"]}}'
    def refuse(key, message):
        fn('blocked/'+key,say(message),'return 0')
        return f'return run function {NS}:blocked/{key}'
    terrain=refuse('terrain','Frostpine: the bed is not loaded or its footing changed. No attempt was used.')
    visitors=refuse('visitors','Frostpine: ask visitors to step away from the bed, then try again. No attempt was used.')
    occupied=refuse('occupied','Frostpine: a Pokémon is already near the bed. Wait and try again. No attempt was used.')
    # A camera or a corpse cannot intersect the spawn. Every living corporeal
    # player still blocks it, regardless of realm, mode, or pilot opt-in.
    visitors_in_bed='@a[gamemode=!spectator,nbt={DeathTime:0s},nbt=!{Health:0.0f},distance=..4]'
    fn('bed',guard(f'function {NS}:eligible'),guard('score @s owhe_request matches 1'),
       *(line.removesuffix('return 0')+terrain for line in footprint(proof['pins'][1:])),
       f'execute positioned {x+.5} {y} {z+.5} if entity {visitors_in_bed} run {visitors}',
       f'execute positioned {x+.5} {y} {z+.5} if entity @e[type=cobblemon:pokemon,distance=..8] run {occupied}',
       'scoreboard players set #pilot owhe_spent 1',
       'scoreboard players set #pilot owhe_result -1',
       f'execute positioned {x+.5} {y} {z+.5} run function {NS}:native_spawn {{species:"{species}"}}',
       f'execute positioned {x+.5} {y} {z+.5} store result score #pilot owhe_result if entity @e[{exactly}]',
       'execute if score #pilot owhe_result matches 1 run '+say('One uncatchable '+species.title()+' was detected at the bed. No custom aggression is active.'),
       'execute unless score #pilot owhe_result matches 1 run '+say('No unique matching specimen could be confirmed. Ask staff; this attempt will not repeat.'),
       f'function {NS}:operator/disarm','return 1')
    fn('native_spawn',f'$spawnpokemon $(species) level={level} uncatchable')
    return out


def parser_fixture(pack):
    out={k:v.replace('type=cobblemon:pokemon','type=minecraft:husk')
         for k,v in pack.items() if not k.startswith('data/minecraft/tags/function/')}
    out['pack.mcmeta']='{"pack":{"pack_format":48,"description":"Syntax only; DO NOT INSTALL"}}'
    out[f'data/{NS}/function/native_spawn.mcfunction']='return 0\n'
    return out


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','routes','hunts','out'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--parser-fixture',type=Path)
    a=p.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    if a.parser_fixture and (a.parser_fixture==a.out or a.parser_fixture.exists()
                             or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip')):
        raise ValueError('Need a separate new DO-NOT-INSTALL.zip path')
    pack=build(verify(a.catalog,a.routes,a.hunts))
    export(pack,a.out)
    if a.parser_fixture:export(parser_fixture(pack),a.parser_fixture)
    print(sha256(a.out.read_bytes()).hexdigest())


if __name__=='__main__':main()
