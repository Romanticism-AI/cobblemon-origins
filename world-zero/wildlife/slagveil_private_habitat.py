"""One dry late Moltres habitat; does not activate hunting or change terrain."""
from argparse import ArgumentParser
from hashlib import file_digest, sha256
import json
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import CAT, read_region
from rushwater_private_pilot import render
from wildlife_bridge import export

TEN = '2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
EIGHT = '2c0826cc3acdbebb8b9313bec5d7fa79443935b4ee85d18fe5bbdc567747a4c2'
SLAG = '6156819c23d83212155da9653a96649bf76ac8ed785b82f8297fbe9129daf34f'
REGION = 'region/r.-2.4.mca'
NEW = '23a68370f082c8b1739b2a4ea0e2b77330ab2b39d013e2c364194aac58fde49b'
OLD = '273dbf8ab5e35e676043e44a483eb0adbf2602a478c42c4fab113aa4136a9c02'
NS = 'origins_slagveil_talus'
DRY = {'blackstone', 'basalt', 'tuff', 'polished_tuff', 'polished_andesite', 'obsidian', 'terracotta'}
STRUCTURE = {'copper_block', 'dark_oak_planks', 'stone_bricks', 'spruce_planks',
             'polished_basalt', 'polished_tuff', 'tuff_bricks'}
ROOT, FAMILY, LEVEL = 'Geodude', 'F001', 8
COURSE = ((-645,165,2193),(-645,165,2192),(-645,165,2191),(-645,164,2190),
          (-645,163,2189),(-645,162,2188),(-645,161,2187),(-645,161,2186),
          (-645,160,2185),(-645,159,2184),(-645,159,2183),(-645,159,2182),
          (-645,158,2181),(-645,158,2180))
BED, STAND = COURSE[0], COURSE[6]


def pin(path, expected):
    if not path.is_file() or path.is_symlink():
        raise ValueError(f'Expected ordinary pinned input: {path.name}')
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(f'Incorrect input digest: {path.name}')


def verify(ten, eight, overlay, catalog):
    for p, h in ((ten, TEN), (eight, EIGHT), (overlay, SLAG), (catalog, CAT)):
        pin(p, h)
    with ZipFile(ten) as t, ZipFile(eight) as e, ZipFile(overlay) as z:
        body, prior = t.read(REGION), e.read(REGION)
        if (sha256(body).hexdigest() != NEW or body != z.read(REGION)
                or sha256(prior).hexdigest() != OLD):
            raise ValueError('Slagveil region is not the exact additive official readback')
        trails = json.loads(z.read('Slagveil-Ravine-Proof.json'))
    row = next(v for v in json.loads(catalog.read_text())['registry'] if v['id'] == FAMILY)
    if row['species'] != ROOT or 'Moltres' not in row['realms'] or row['approval'] != 'user_approved':
        raise ValueError('Expected exact Stage I realm and explicitly approved Stage II root')
    blocks, old = read_region(body, -2, 4), read_region(prior, -2, 4)
    if not all(blocks.get(p) == m for p, m in old.items()):
        raise ValueError('Changed an existing terrain voxel')
    authored = {tuple(p) for t in trails['trails'] for p in t}
    if COURSE[-1] not in {tuple(p) for p in trails['trails'][3]}:
        raise ValueError('Missing signed trail retreat')
    protected = {(x,z) for x,y,z in authored | old.keys()}
    protected |= {(x,z) for (x,y,z),m in blocks.items() if m in STRUCTURE or m.endswith('_ore')}

    def floor(p):
        x, y, z = p
        m = blocks.get((x, y-1, z))
        if m not in DRY or any((x,y+k,z) in blocks for k in range(3)):
            raise ValueError(f'Unsafe talus footing at {p}')
        return m

    for a, b in zip(COURSE, COURSE[1:]):
        x, y, z = a
        u, v, w = b
        floor(a)
        floor(b)
        if (abs(x-u)+abs(z-w) != 1 or abs(y-v) > 1 or (u,min(y,v)+2,w) in blocks
                or (x,min(y,v)+2,z) in blocks or (x,z) in protected):
            raise ValueError('Reserve overlap or non-reciprocal terrain retreat')
    x,y,z = BED
    bed = [(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
    pins = [(*p,floor(p)) for p in (STAND,*bed)]
    buffer = min(max(abs(a-u),abs(c-v)) for a,_,c in bed for u,v in protected)
    sight_distance = sum((a-b)**2 for a,b in zip(BED,STAND,strict=True))
    obsidian = min(max(abs(x-a),abs(y-b),abs(z-c)) for (a,b,c),m in blocks.items()
                   if m == 'obsidian' and (a,b,c) not in old)
    if buffer < 5 or floor(BED) != 'blackstone' or sight_distance <= 16 or obsidian > 17:
        raise ValueError('Habitat material, geological setting or reserve buffer differs')
    return dict(terrain_sha256=TEN, region_sha256=NEW, registry_sha256=CAT, species=ROOT,
                family=FAMILY, level=LEVEL, pins=pins, retreat=COURSE,
                retreat_steps=len(COURSE)-1, min_bed_buffer=buffer,
                nearby_new_obsidian_chebyshev=obsidian, native_players_verified=False,
                default_off=True, natural_spawn_enabled=False, behavior_enabled=False)


def build(proof, stock=False):
    files = render(proof, stand=STAND, bed=BED, species=ROOT.lower(), namespace=NS,
                   prefix='owsg', name='Slagveil Blackstone Talus', realm=3, stock=stock,
                   level=LEVEL, extra_floor=DRY)
    key = f'data/{NS}/function/eligible.mcfunction'
    files[key] = 'execute unless score @s owzp_lv matches 7..10 run return 0\n'+files[key]
    return files


def main():
    p = ArgumentParser(description=__doc__)
    for name in ('ten', 'eight', 'overlay', 'catalog', 'out'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--parser-fixture', type=Path)
    p.add_argument('--private-proposal-only', action='store_true', required=True)
    a = p.parse_args()
    if a.out.exists() or (a.parser_fixture and (a.parser_fixture==a.out or a.parser_fixture.exists()
            or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip'))):
        p.error('Require fresh private destinations and separate parser-only fixture')
    proof = verify(a.ten,a.eight,a.overlay,a.catalog)
    export(build(proof),a.out)
    if a.parser_fixture:
        export(build(proof,True),a.parser_fixture)


if __name__ == '__main__':
    main()
