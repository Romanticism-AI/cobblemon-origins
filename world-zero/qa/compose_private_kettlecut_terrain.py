"""Add only the exact Kettlecut Anvil region; the existing Slatewake stays pinned."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_leegrass_terrain import RECEIPT, SCHEMA
from kettlecut_reach import REGION, SOURCE, SLATEWAKE_REGION, SLATEWAKE_NEW, read
from rimefold_basin import digest, pinned, req, zip_item

BASE = '379b0f35761fc92763a9fd98a094c8759ba29c0dee1056cd92b2fc7e268eb13d'
OVERLAY = 'b7bf709e22f0323e7d03a7f8aed18362f05cc45f17beea6330d7e1831b60992f'
TARGET = '3b63b434bbc971efdc632f921177fb8ed46dc02b8b0cc443f3cad1e7ca90efbe'
DELTAS = (63, 72589, 11895)


def compose(base, overlay, dest):
    pinned(base.read_bytes(), BASE)
    pinned(overlay.read_bytes(), OVERLAY)
    with ZipFile(base) as z, ZipFile(overlay) as t:
        r = json.loads(z.read(RECEIPT))
        req(r['schema'] == SCHEMA and len(r['regions']) == 42
            and sorted(z.namelist()) == sorted([RECEIPT, 'README.txt', *r['regions']]), 'unexpected base')
        req(t.namelist() == [REGION, 'Kettlecut-Reach-Proof.json'], 'unexpected overlay')
        req(REGION != SLATEWAKE_REGION and r['regions'][SLATEWAKE_REGION]['sha256'] == SLATEWAKE_NEW
            and digest(z.read(SLATEWAKE_REGION)) == SLATEWAKE_NEW, 'Slatewake changed')
        before, old = read(pinned(z.read(REGION), SOURCE))
        after, new = read(pinned(t.read(REGION), TARGET))
        old_columns = {p[::2] for p in old}
        added_columns = {p[::2] for p in new} - old_columns
        req(all(new.get(p) == v for p, v in old.items())
            and all(p[::2] in added_columns for p in new.keys()-old.keys()), 'old cells or columns changed')
        req((len(after)-len(before), len(new)-len(old), len(added_columns)) == DELTAS,
            'unexpected Kettlecut footprint')
        req(sum(after[k] == v for k, v in before.items()) == 172, 'older packet preservation changed')
        r['regions'][REGION] = {'chunks': len(after), 'dry_blocks': len(new), 'sha256': TARGET}
        for key, delta in zip(('terrain_chunks','dry_blocks','dry_columns'), DELTAS):
            r[key] += delta
        r['private_added_fields'].append({'name':'Kettlecut Reach','region':REGION,'saved_columns':DELTAS[-1]})
        regions = [(n, t.read(n) if n == REGION else z.read(n)) for n in sorted(r['regions'])]
        req(all(digest(raw) == r['regions'][n]['sha256'] for n, raw in regions), 'wrong composed region')
        with ZipFile(dest, 'x') as out:
            for name, raw in regions:
                zip_item(out, name, raw)
            zip_item(out, RECEIPT, json.dumps(r,indent=2,sort_keys=True).encode()+b'\n')
            zip_item(out, 'README.txt', b'ORIGINS private eight-field terrain audit only. No world metadata, packs or runtime.\n')
    return {'base':BASE,'overlay':OVERLAY,'archive':digest(dest.read_bytes()),'replacement':REGION,
            'unchangedRegions':41,'savedColumns':r['dry_columns'],'dryBlocks':r['dry_blocks'],
            'chunks':r['terrain_chunks'],'unchangedSlatewakeRegion':SLATEWAKE_NEW,'gameplayVerified':False}


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('base','overlay','destination'):
        cli.add_argument(arg,type=Path)
    a=cli.parse_args()
    print(json.dumps(compose(a.base,a.overlay,a.destination),indent=2))
