"""Extract a dry starter gather route from immutable hosted Anvil, without changing it."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from archive_hike_plan import REGION, navigator, region_chunks

HOSTED = '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
HOME = (-1176, 116, -502)
TREE = (-1253, 107, -434)


def plan(source):
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != HOSTED:
        raise ValueError('Require exact hosted Anvil for the rooted Frostpine walk')
    blocks = {}
    with ZipFile(source) as archive:
        for member in archive.namelist():
            if not (match := REGION.fullmatch(member)):
                continue
            rx, rz = map(int, match.groups())
            if rx != -3 or rz not in (-2, -1):
                continue
            for cx, cz, cells in region_chunks(archive.read(member), rx, rz):
                for (x, y, z), item in cells.items():
                    x += cx*16
                    z += cz*16
                    if -1350 <= x <= -1140 and -550 <= z <= -340 and 86 <= y <= 136:
                        blocks[x, y, z] = item
    if sha256(source.read_bytes()).hexdigest() != HOSTED:
        raise ValueError('Source changed during Anvil inspection')
    feet, search = navigator(blocks)
    route = search(HOME, TREE)
    if len(route) != 170 or len(set(route)) != len(route):
        raise ValueError('Unexpected altered Frostpine route geometry')
    return {
        'schema': 'origins/rooted-frostpine-native-walk-plan/1', 'hostedSha256': HOSTED,
        'geometryOnly': True, 'operatorPlacement': False,
        'route': [[x, y, z, feet[x,z][y].removeprefix('minecraft:')] for x, y, z in route],
    }


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('exact_hosted_rehearsal', type=Path)
    parser.add_argument('new_plan', type=Path)
    a = parser.parse_args()
    result = plan(a.exact_hosted_rehearsal)
    with a.new_plan.open('x') as f:
        json.dump(result, f, separators=(',', ':'), sort_keys=True)
        f.write('\n')
