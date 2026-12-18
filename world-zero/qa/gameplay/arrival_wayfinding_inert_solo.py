"""Pin the enabled-but-noninitializing Solo package in the exact dry cassette."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'platform'))
from save_evidence import read_nbt

WORLD = 'ORIGINS-Private-Rehearsal'
SOLO = 'ORIGINS-Canonical-Solo-Admission-OFF.zip'
SOLO_SHA = 'af0953cbf1754e74a1a19e15da86536aa0230b3dc0d243b25071542dd87eafeb'
LEVEL_SHA = 'e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
CALL = re.compile(rb'origins_solo:(?:load|operator/(?:bootstrap|arm|admit))\b')


def check(root):
    world = root / WORLD
    level = world / 'level.dat'
    package = world / 'datapacks' / SOLO
    if any(p.is_symlink() or not p.is_file() or sha256(p.read_bytes()).hexdigest() != pin
           for p, pin in ((level, LEVEL_SHA), (package, SOLO_SHA))):
        raise ValueError('Exact level.dat and inert Solo pack required')
    settings = read_nbt(level)['Data']['DataPacks']
    if settings['Disabled'] != [] or 'file/' + SOLO not in settings['Enabled']:
        raise ValueError('Solo must be present in the stock enabled list; never convert it to a disabled pack')
    with ZipFile(package) as z:
        for kind in ('load', 'tick'):
            if json.loads(z.read(f'data/minecraft/tags/function/{kind}.json')) != {'values': []}:
                raise ValueError('Solo must retain the empty native load/tick hook')
        for name in ('load', 'operator/bootstrap', 'operator/arm', 'operator/admit'):
            if z.read(f'data/origins_solo/function/{name}.mcfunction').splitlines()[0] != b'return 0':
                raise ValueError('Solo authority must return before any side effects')
        data = json.loads(z.read('scope.json'))
        if data['loadHook'] is not False or data['armedOnLoad'] is not False or data['public'] is not False:
            raise ValueError('Solo must remain inert, private, and offline')
    for p in (world / 'datapacks').iterdir():
        if p.name == SOLO:
            continue
        with ZipFile(p) as z:
            for entry in z.namelist():
                if entry.endswith(('.mcfunction', '.json')) and CALL.search(z.read(entry)):
                    raise ValueError(f'Unexpected cross-pack initializer entry for Solo in {p.name}')
    return {'soloSha256': SOLO_SHA, 'stockEnabled': True, 'emptyLoadAndTick': True,
            'earlyReturnsBeforeWork': True, 'crossPackInitializer': False}


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__); p.add_argument('root', type=Path)
    print(json.dumps(check(p.parse_args().root), sort_keys=True))
