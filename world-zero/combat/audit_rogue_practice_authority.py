"""Packaged Rogue practice authority preflight, not a positive damage trial."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from canonical_drills import NS, build, verify

PREFIX = f'data/{NS}/function/'
DUMMY = ('@e[type=minecraft:husk,tag=owad.frostpine_dummy,nbt={NoAI:1b,'
         'DeathLootTable:"minecraft:empty"},distance=..0.62,sort=nearest,limit=1]')
FIXED = '@s[x=-1294.5,y=105,z=-446.5,distance=..0.85]'
GUARD = f'execute unless function {NS}:bound_cast run return 0'
SPEED = ('execute if score @s owad_hit matches 1 store success score @s owad_valid '
         'run effect give @s minecraft:speed 2 0 true')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def policy(files):
    functions = {name[len(PREFIX):-len('.mcfunction')]: body.splitlines()
                 for name,body in files.items() if name.startswith(PREFIX) and name.endswith('.mcfunction')}
    trace = functions['trace']
    impact = functions['impact']
    cast = functions['cast']
    rogue = functions['role/2']
    require(trace[0] == impact[0] == rogue[0] == GUARD, 'trace, impact and Rogue need live cast authority')
    require(trace.index(f'execute if entity {DUMMY} run return run function {NS}:impact')
            > trace.index('execute unless loaded ~ ~ ~ run return 0'), 'ray cannot resolve an unchecked target')
    witness = f'execute store success score @s owad_valid as {DUMMY} if entity {FIXED}'
    witness_at = impact.index(witness)
    require(impact[witness_at-1] == 'scoreboard players set @s owad_valid 0' and
            impact[witness_at+1] == 'execute unless score @s owad_valid matches 1 run return 0',
            'fixed target authorization is not cleared and checked prior to damage')
    damage = [f'execute if score @s owad_power matches {power} store success score @s owad_hit '
              f'run damage {DUMMY} {power} minecraft:player_attack by @s' for power in (2,3,4)]
    actual = [(path,line) for path,lines in functions.items() for line in lines
              if re.search(r'(?<![\w:])damage ',line) and 'tellraw ' not in line]
    require(actual == [('impact',line) for line in damage] and impact[-len(damage):] == damage,
            'damage must reuse the exact checked dummy and have no secondary path')
    require(cast[0] == f'execute unless function {NS}:session run return 0' and
            cast.index('scoreboard players set @s owad_cast 1') >
            next(i for i,l in enumerate(cast) if l.startswith('execute unless score @s owad_cool matches 0 ')),
            'cooldown must be checked before granting the cast')
    require(rogue[1:3] == ['execute unless score @s owzp_class matches 2 run return 0',
                          'scoreboard players set @s owad_cool 180'], 'Rogue authority/cooldown changed')
    require(rogue.index('scoreboard players set @s owad_hit 0') <
            rogue.index(f'execute anchored eyes positioned ^ ^ ^0.5 anchored feet run function {NS}:trace') <
            rogue.index(SPEED), 'failed or stale hits must not grant Rogue speed')
    require([(path,line) for path,lines in functions.items() for line in lines
             if 'effect give' in line and 'minecraft:speed' in line] == [('role/2',SPEED)],
            'unexpected Rogue speed effect path')


def audit(proof, job, archive):
    canonical = build(verify(proof,job), sha256(proof.read_bytes()).hexdigest())
    with ZipFile(archive) as z:
        records=z.infolist()
        require(len(records)==len(canonical) and {r.filename for r in records}==set(canonical)
                and all(r.file_size <= 65536 for r in records), 'unexpected, oversize or duplicate archive entries')
        members={r.filename:z.read(r).decode('utf-8') for r in records}
    policy(members)
    require(members==canonical,'packaging differs from exact reviewed source')
    return {'schema':'origins/rogue-ordinary-target-preflight/1',
            'archive_sha256':sha256(archive.read_bytes()).hexdigest(),
            'ray_witness_and_damage_require_same_exact_dummy':True,
            'rogue_speed_requires_real_damage_success':True,
            'ordinary_target_combat_entry_present':False,
            'native_damage_measured':False,'native_cooldown_measured':False}


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    for name in ('proof','job','archive'):
        cli.add_argument(name,type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(audit(args.proof,args.job,args.archive),indent=2))
    except (ValueError, OSError, KeyError, StopIteration) as exc:
        cli.exit(1,f'REFUSED: {exc}\n')
