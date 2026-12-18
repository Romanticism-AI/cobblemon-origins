"""Verify the one unmodified diagnostic gravity column in the exact archive."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import file_digest
from io import BytesIO
from json import loads
from zipfile import ZipFile
from articuno_guardian_seats import read_blocks

BASE = '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REGION = 'region/r.-3.-1.mca'
OFFICIAL_SHA = 'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
REGION_SHA = '38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40'


def verify(archive):
    with archive.open('rb') as raw:
        if file_digest(raw,'sha256').hexdigest() != BASE:
            raise ValueError('expected exact historic Vanilla fixture')
    read = read_blocks(archive, {REGION: REGION_SHA})
    if read((-1294,104,-455)) != 'minecraft:andesite':
        raise ValueError('expected untouched dry landing support')
    if not all(read((-1294,y,-455)) == 'minecraft:air' for y in range(105,116)):
        raise ValueError('expected unobstructed release, body, and landing column')
    return REGION_SHA


def verify_hazard(server):
    with server.open('rb') as raw:
        if file_digest(raw,'sha256').hexdigest() != OFFICIAL_SHA:
            raise ValueError('expected exact official stock jar')
    with ZipFile(server) as outer, ZipFile(BytesIO(outer.read('META-INF/versions/1.21.1/server-1.21.1.jar'))) as inner:
        def members(tag):
            return loads(inner.read(f'data/minecraft/tags/damage_type/{tag}.json'))['values']
        if ('minecraft:fall' not in members('is_fall') or
                'minecraft:fall' not in members('bypasses_armor') or
                any('minecraft:fall' in members(tag) for tag in ('bypasses_effects','bypasses_resistance'))):
            raise ValueError('pinned fall behavior does not expose the expected Resistance comparison')


if __name__ == '__main__':
    cli=ArgumentParser(description=__doc__); cli.add_argument('archive',type=Path)
    cli.add_argument('server',type=Path); a=cli.parse_args()
    verify_hazard(a.server)
    print(verify(a.archive))
