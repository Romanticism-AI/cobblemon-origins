"""Disposable exact nine-field native command smoke; never register gameplay."""
import argparse
from hashlib import file_digest
from io import BytesIO
from time import monotonic, sleep
import json
from pathlib import Path
import re
import shutil
import tempfile
from zipfile import ZipFile

from gustbreak_native_smoke import digest, run_beds
from kettlecut_private_habitats import EIGHT, KETTLE_REGION, REGION, SITES as SOURCE, read_region
from native_spawn_smoke import stage

NINE = 'dcc93f931673ec3a8b7ffc962b7d5f084faa3ffcd5d0b6fdd1073594037496f7'
OFF = {
    'spruce-lee': 'c35d97859a35b706a57facc79dc8e23e915946518b067f7e61a05521365327d2',
    'cold-rim': '832e6d6b9cc5342a2c2d376c4c9a1eb147b59bdd2b7167c1d3d1f4a0d260836c',
}
SITES = {key: dict(ns=s['ns'], bed=s['route'][0], root=s['species'], level=s['level'])
         for key, s in SOURCE.items()}
REGION_NAME = re.compile(r'region/r[.]-?\d+[.]-?\d+[.]mca')


def prepare(root, terrain, packs):
    if set(packs) != set(SITES):
        raise ValueError('Both distinct OFF pilot inputs are required')
    if terrain.is_symlink() or not terrain.is_file():
        raise ValueError('Expected an ordinary pinned terrain ZIP')
    # Inspect each source on the same open file used for digest/read.
    with terrain.open('rb') as src:
        if file_digest(src, 'sha256').hexdigest() != NINE:
            raise ValueError('Expected exact nine-field archive')
        src.seek(0)
        with ZipFile(src) as world:
            names = world.namelist()
            files = sorted(n for n in names if REGION_NAME.fullmatch(n))
            if len(names) != len(set(names)) or len(files) != 42:
                raise ValueError('Unexpected archive layout')
            blocks = read_region(digest(world.read(REGION), KETTLE_REGION), -4, -3)
            region = root / 'fixture/region'
            region.mkdir(parents=True)
            for name in files:
                with world.open(name) as source, (region / Path(name).name).open('xb') as target:
                    shutil.copyfileobj(source, target)
    target = root / 'fixture/datapacks/command_fixture'
    shutil.rmtree(target)
    target.mkdir()
    (target / 'pack.mcmeta').write_text(
        '{"pack":{"pack_format":48,"description":"Disposable exact Kettlecut macros only"}}')
    results = {}
    for key, cfg in SITES.items():
        path = packs[key]
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 32768:
            raise ValueError('Expected small ordinary OFF pack')
        name = f"data/{cfg['ns']}/function/native_spawn.mcfunction"
        with ZipFile(BytesIO(digest(path.read_bytes(), OFF[key]))) as pack:
            macro = pack.read(name)
            proof = json.loads(pack.read(cfg['ns'].replace('_', '-')+'-proof.json'))
        x, y, z = cfg['bed']
        expected = [(a, y, c) for a in range(x-1, x+2) for c in range(z-1, z+2)]
        if (macro != f"$spawnpokemon $(species) level={cfg['level']} uncatchable\n".encode()
                or proof['archive'] != EIGHT or proof['region'] != KETTLE_REGION
                or proof['species'] != cfg['root'] or proof['level'] != cfg['level']
                or proof['default_off'] is not True or proof['ecology_enabled'] is not False
                or [tuple(pin[:3]) for pin in proof['pins'][1:]] != expected):
            raise ValueError('Unexpected Kettlecut macro or signed footprint')
        for a, b, c, material in proof['pins'][1:]:
            if blocks.get((a, b-1, c)) != material or any((a, b+k, c) in blocks for k in range(3)):
                raise ValueError(f'Exact Anvil bed differs at {(a, b, c)}')
        (target / name).parent.mkdir(parents=True)
        (target / name).write_bytes(macro)
        results[key] = proof
    return results, len(files)


def cleanup(c, sites):
    # Only the two exact verified fixture specimens, while temporary tickets
    # still hold both beds. Loot is disabled for operator disposal alone.
    c.command('gamerule doMobLoot false', rb'Gamerule doMobLoot is now set to: false')
    for i, site in enumerate(sites.values()):
        x, y, z = site['bed']
        at = f'execute in minecraft:overworld positioned {x+.5} {y} {z+.5}'
        near = 'type=cobblemon:pokemon,distance=..2'
        nbt = (f'nbt={{Pokemon:{{Species:"cobblemon:{site["root"].lower()}",'
               f'Level:{site["level"]},PokemonData:["uncatchable"]}}}}')
        c.command(f'{at} run kill @e[{near},{nbt}]', rb'Killed .+')
        for k, selector in enumerate((near, 'type=minecraft:item,distance=..12',
                                      'type=minecraft:experience_orb,distance=..12')):
            label = f'#clean{i}_{k}'
            until = monotonic() + 5
            while True:
                c.write(f'scoreboard players set {label} oz_spawn_count 0')
                c.write(f'{at} store result score {label} oz_spawn_count if entity @e[{selector}]')
                c.command(f'scoreboard players get {label} oz_spawn_count',
                          fr'{label} has [0-9]+ \[oz_spawn_count\]'.encode())
                if b' has 0 ' in c.history[-1]:
                    break
                if k != 0 or monotonic() >= until:
                    raise ValueError(f'Fixture disposal left entities for {label}')
                sleep(.1)
    c.command('gamerule doMobLoot true', rb'Gamerule doMobLoot is now set to: true')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ('cache', 'terrain', *OFF):
        p.add_argument('--'+flag, type=Path, required=True)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preflight-only', action='store_true')
    mode.add_argument('--accept-eula-for-this-fixture', action='store_true')
    p.add_argument('--java', type=Path)
    a = p.parse_args()
    packs = {'spruce-lee': a.spruce_lee, 'cold-rim': a.cold_rim}
    install = lambda root: prepare(root, a.terrain, packs)
    if a.preflight_only:
        with tempfile.TemporaryDirectory(prefix='origins-kettlecut-preflight-') as tmp:
            root = Path(tmp)
            stage(a.cache, root)
            proofs, n = install(root)
            print(json.dumps(dict(preflight_only=True, launched=False, regions=n,
                                  inputs=OFF, terrain=NINE, region=KETTLE_REGION,
                                  habitat_footprints={k: v['pins'] for k, v in proofs.items()}),
                             indent=2))
        return
    if a.java is None:
        p.error('--java required for scoped native run')
    beds, n = run_beds(a.cache, a.java, install, SITES, cleanup=cleanup)
    print(json.dumps(dict(schema='origins/kettlecut-native-command-no-player/1',
                          beds=beds, regions=n, terrain=NINE, region=KETTLE_REGION,
                          packs=OFF, zero_players=True, online_mode=True, empty_whitelist=True,
                          specimen_cleanup_verified=True, temporary_chunk_tickets_released=True,
                          clean_all_dimensions=True, temporary_world_deleted=True,
                          natural_spawning_verified=False, authentic_players_verified=False,
                          battle_behavior_or_rewards_verified=False), indent=2))


if __name__ == '__main__':
    main()
