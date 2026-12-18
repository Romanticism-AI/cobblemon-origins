"""Run a one-specimen Cobblemon command/selector smoke, never a connected hunt."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import select
import shutil
import subprocess
import tempfile
from time import monotonic
from zipfile import ZipFile

from canonical_hunt_pilot import NS, STAND, TRIAL, build

LOCK = Path(__file__).resolve().parents[1] / 'platform/platform-lock.json'
AT = 'execute in minecraft:overworld positioned 8.5 80 8.5'
NEAR = 'type=cobblemon:pokemon,distance=..2'
SWINUB = NEAR + ',nbt={Pokemon:{Species:"cobblemon:swinub",PokemonData:["uncatchable"]}}'
RUSHWATER_SHA = 'ca3bd8fb93eb28883c9c9c245fa60e46472c773cb45c913d565ea173f00e108c'
RUSHWATER_NS = 'origins_rushwater_pilot'
EMBER_NS = 'origins_ember_pilot'
EMBER_SHA = 'd451188cae19c877566029a69cb31d3189a0edd3dfa393288f80ed04acd2b652'
CONSOLE = rb'\[[0-9:]+\] \[Server thread/INFO\]: '
PROPERTIES = dict((
    ('server-ip', '127.0.0.1'), ('server-port', '0'), ('online-mode', 'true'),
    ('white-list', 'true'), ('enforce-whitelist', 'true'), ('enforce-secure-profile', 'true'),
    ('enable-rcon', 'false'), ('enable-query', 'false'), ('enable-command-block', 'false'),
    ('level-name', 'fixture'), ('level-type', 'minecraft:flat'), ('spawn-protection', '0'),
    ('view-distance', '3'), ('simulation-distance', '3'), ('generate-structures', 'false'),
    ('spawn-animals', 'false'), ('spawn-monsters', 'false'),
))


def proposal_macro(path, digest, namespace):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 32768:
        raise ValueError('Expected an ordinary exact private pilot ZIP')
    payload = path.read_bytes()
    if sha256(payload).hexdigest() != digest:
        raise ValueError('Private pilot ZIP digest mismatch')
    from io import BytesIO
    with ZipFile(BytesIO(payload)) as pack:
        name = f'data/{namespace}/function/native_spawn.mcfunction'
        macro = pack.read(name)
    if macro != b'$spawnpokemon $(species) level=2 uncatchable\n':
        raise ValueError('Unexpected private native macro')
    return name, macro


def rushwater_macro(path):
    return proposal_macro(path, RUSHWATER_SHA, RUSHWATER_NS)


def stage(base, root, rushwater=None, ember=None):
    if rushwater and ember:
        raise ValueError('Select only one optional native macro')
    # Reuse the canonical release lock. Do not copy configurations, worlds, packs or sidecars.
    import hashlib
    locked = json.loads(LOCK.read_text())['artifacts']
    for record in locked:
        source = base / record['file']
        if not source.is_file() or source.is_symlink():
            raise ValueError(f'Missing pinned {record["file"]}')
        with source.open('rb') as inp:
            if hashlib.file_digest(inp, 'sha256').hexdigest() != record['sha256']:
                raise ValueError(f'Digest mismatch: {record["file"]}')
        out = root / record['file']
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, out)
    # Official Fabric launcher can bootstrap the same locked game itself in
    # a fresh connected CI runner. A trusted local cache is optional.
    for piece in ('libraries', '.fabric/server'):
        source = base / piece
        if source.is_symlink() or (source.exists() and (not source.is_dir()
                                                    or any(p.is_symlink() for p in source.rglob('*')))):
            raise ValueError(f'Untrusted cache: {piece}')
        if source.is_dir():
            shutil.copytree(source, root / piece)
    for name in ('whitelist.json', 'ops.json'):
        (root / name).write_text('[]\n')
    (root / 'server.properties').write_text(''.join(f'{k}={v}\n' for k, v in PROPERTIES.items()))

    # Install the authored macro only, without load/tick hooks, gates, terrain claims or field eligibility.
    x, y, z = TRIAL
    pins = [[*STAND, 'stone']] + [[a, y, c, 'stone'] for a in range(x-1,x+2) for c in range(z-1,z+2)]
    name = f'data/{NS}/function/native_spawn.mcfunction'
    name, content = (proposal_macro(ember, EMBER_SHA, EMBER_NS) if ember else
                     rushwater_macro(rushwater) if rushwater else
                     (name, build({'pins': pins})[name].encode()))
    pack = root / 'fixture/datapacks/command_fixture'
    (pack / name).parent.mkdir(parents=True)
    (pack / 'pack.mcmeta').write_text('{"pack":{"pack_format":48,"description":"Disposable native command smoke"}}')
    (pack / name).write_bytes(content)


class Console:
    def __init__(self, proc):
        self.proc, self.buffer, self.history = proc, b'', []

    def write(self, command):
        self.proc.stdin.write((command + '\n').encode())
        self.proc.stdin.flush()

    def wait(self, pattern, seconds=15):
        end = monotonic() + seconds
        while monotonic() < end:
            if b'\n' in self.buffer:
                line, self.buffer = self.buffer.split(b'\n', 1)
                self.history.append(line)
                if b' joined the game' in line:
                    raise ValueError('Unexpected client joined isolated fixture')
                if re.fullmatch(CONSOLE + pattern, line):
                    return
                continue
            ready, _, _ = select.select([self.proc.stdout], [], [], max(0, end-monotonic()))
            if ready:
                incoming = os.read(self.proc.stdout.fileno(), 65536)
                if not incoming:
                    break
                self.buffer += incoming
        excerpt = '\n'.join(row.decode(errors='replace') for row in self.history[-12:])
        raise ValueError(f'No native confirmation for {pattern!r}\n{excerpt}')

    def command(self, command, pattern):
        self.write(command)
        self.wait(pattern)


def fixture(console, rushwater=False, ember=False):
    zero = rb'There are 0 of a max of 20 players online: ?'
    console.command('list', zero)
    console.command('gamerule doMobSpawning false', rb'Gamerule doMobSpawning is now set to: false')
    console.command('execute in minecraft:overworld run forceload add 8 8', rb'Marked chunk \[0, 0\].*')
    console.command('execute in minecraft:overworld run fill 5 79 5 11 79 11 stone', rb'Successfully filled 49 block\(s\)')
    console.command('scoreboard objectives add oz_spawn_count dummy', rb'Created new objective .*')

    def count(label, selector, amount):
        console.write(f'{AT} store result score #{label} oz_spawn_count if entity @e[{selector}]')
        console.command(f'scoreboard players get #{label} oz_spawn_count',
                        fr'#{label} has {amount} \[oz_spawn_count\]'.encode())

    count('before', NEAR, 0)
    namespace, species, wrong = (EMBER_NS, 'numel', 'spearow') if ember else (RUSHWATER_NS, 'spearow', 'swinub') if rushwater else (NS, 'swinub', 'numel')
    selector = SWINUB.replace('cobblemon:swinub', 'cobblemon:'+species)
    console.write(f'{AT} run function {namespace}:native_spawn {{species:"{species}"}}')
    count('total', NEAR, 1)
    count('canonical', selector, 1)
    if rushwater or ember:
        count('level_two', selector.replace('Pokemon:{', 'Pokemon:{Level:2,'), 1)
    count('wrong_species', selector.replace('cobblemon:'+species, 'cobblemon:'+wrong), 0)
    console.command('list', zero)
    console.command('save-all flush', rb'Saved the game')


def run(base, java, rushwater=None, ember=None):
    with tempfile.TemporaryDirectory(prefix='origins-native-spawn-') as directory:
        root = Path(directory)
        stage(base, root, rushwater, ember)
        (root / 'eula.txt').write_text('eula=true\n')
        with subprocess.Popen([str(java), '-Xmx2048m', '-jar', 'fabric-server.jar', 'nogui'],
                              cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, start_new_session=True) as proc:
            console = Console(proc)
            try:
                console.wait(rb'Done \([0-9.]+s\)!.*', 100)
                fixture(console, rushwater is not None, ember is not None)
                console.write('stop')
                console.wait(rb'Stopping server')
                if rushwater or ember:
                    console.wait(rb'ThreadedAnvilChunkStorage: All dimensions are saved', 20)
                if proc.wait(timeout=20):
                    raise ValueError('Native server exited unsuccessfully')
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()
        extra = {'pilot_zip_sha256': EMBER_SHA if ember else RUSHWATER_SHA, 'expected_level': 2, 'clean_stop': True} if rushwater or ember else {}
        return {'schema': 'origins/native-spawn-command-no-player/1', 'species': 'cobblemon:numel' if ember else 'cobblemon:spearow' if rushwater else 'cobblemon:swinub',
                'zero_players': True, 'matching_uncatchable_entities': 1, 'other_species_matches': 0,
                'authenticated_client_verified': False, 'natural_spawning_verified': False,
                'hunt_battle_or_reward_verified': False, 'temporary_world_deleted': True, **extra}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cache', type=Path, required=True)
    cli.add_argument('--java', type=Path, required=True, help='Java 21 executable')
    cli.add_argument('--accept-eula-for-this-fixture', action='store_true', required=True)
    optional = cli.add_mutually_exclusive_group()
    optional.add_argument('--ember-pack', type=Path, help='Exact reviewed Ember OFF pilot ZIP')
    optional.add_argument('--rushwater-pack', type=Path, help='Exact reviewed OFF pilot ZIP; extract only its spawn macro')
    args = cli.parse_args()
    try:
        print(json.dumps(run(args.cache.resolve(strict=True), args.java.resolve(strict=True), args.rushwater_pack, args.ember_pack), indent=2))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        cli.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
