"""Assemble a terrain-only rehearsal from independently sealed base and replacement."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from leegrass_common import REGION, SOURCE, read
from rimefold_basin import digest, pinned, req, zip_item

BASE = 'fd095768747ab27f5d3d03ed908acb0aee3e1be496d3d274ee9541fe72aadf9a'
MEADOW = '1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38'
TARGET = '6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'
SCHEMA = 'origins.world-zero.offline-anvil-receipt.v1'
RECEIPT = 'geometry-receipt.json'


def compose(base, meadow, dest):
    pinned(base.read_bytes(), BASE)
    pinned(meadow.read_bytes(), MEADOW)
    with ZipFile(base) as z, ZipFile(meadow) as m:
        r = json.loads(z.read(RECEIPT))
        req(r['schema'] == SCHEMA and len(r['regions']) == 42
            and sorted(z.namelist()) == sorted([RECEIPT, 'README.txt', *r['regions']]), 'unexpected base archive')
        req(sorted(m.namelist()) == sorted([REGION, 'Leegrass-Common-Proof.json']), 'unexpected meadow archive')
        before, old = read(pinned(z.read(REGION), SOURCE))
        after, new = read(pinned(m.read(REGION), TARGET))
        req(all(new.get(p) == v for p, v in old.items()), 'occupied blocks changed')
        old_columns = {(x, z) for x, _, z in old}
        added_columns = {(x, z) for x, _, z in new} - old_columns
        req(all((x, z) in added_columns for x, y, z in new.keys() - old.keys()),
            'older occupied column was changed')
        req((len(after)-len(before), len(new)-len(old), len(added_columns)) ==
            (36, 34728, 6650), 'unexpected meadow footprint')
        req(sum(after[k] == v for k, v in before.items()) == 96, 'old chunk packet mask changed')
        r['regions'][REGION] = {'chunks': len(after), 'dry_blocks': len(new), 'sha256': TARGET}
        r['terrain_chunks'] += 36
        r['dry_blocks'] += 34728
        r['dry_columns'] += 6650
        r['private_added_fields'] = [{'name': 'Leegrass Common', 'region': REGION, 'saved_columns': 6650}]
        archive = dest
        with ZipFile(archive, 'x') as out:
            for name in sorted(r['regions']):
                raw = m.read(name) if name == REGION else z.read(name)
                req(digest(raw) == r['regions'][name]['sha256'], f'unexpected region: {name}')
                zip_item(out, name, raw)
            zip_item(out, RECEIPT, json.dumps(r, indent=2, sort_keys=True).encode()+b'\n')
            zip_item(out, 'README.txt', b'ORIGINS private seven-field geometry audit only. No world metadata, packs, or runtime.\n')
    return {'base': BASE, 'overlay': MEADOW, 'archive': digest(dest.read_bytes()),
            'replacement': REGION, 'unchangedRegions': 41, 'savedColumns': r['dry_columns'],
            'dryBlocks': r['dry_blocks'], 'chunks': r['terrain_chunks'],
            'runtimeIncluded': False, 'gameplayVerified': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('base', 'meadow', 'destination'):
        cli.add_argument(arg, type=Path)
    a = cli.parse_args()
    print(json.dumps(compose(a.base, a.meadow, a.destination), indent=2))
