"""Compose exact Rainwake into the nine-field geometry without activating anything."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_leegrass_terrain import RECEIPT, SCHEMA
from rainwake_scarp import HOST, SOURCE, REGION, KEPT, read
from rimefold_basin import digest, pinned, req, zip_item

OVERLAY = '54ed363b7de42e0a3f402229bce608292a0ba8225a6b45e22f3846a47e6cb2cc'
TARGET = '03670914fa08d6925c96308a75b5b24e889712522c2a664e5aec5a91cf0c332d'
DELTAS = (57,81955,11704)


def compose(base,overlay,dest):
    pinned(base.read_bytes(),HOST)
    pinned(overlay.read_bytes(),OVERLAY)
    with ZipFile(base) as z, ZipFile(overlay) as p:
        r=json.loads(z.read(RECEIPT))
        req(r['schema']==SCHEMA and len(r['regions'])==42 and
            sorted(z.namelist())==sorted([RECEIPT,'README.txt',*r['regions']]),'unexpected base')
        req(p.namelist()==[REGION,'Rainwake-Scarp-Proof.json'],'unexpected overlay')
        req(REGION not in KEPT and all(r['regions'][k]['sha256']==sha and digest(z.read(k))==sha
            for k,sha in KEPT.items()),'older Zapdos geometry changed')
        before,old=read(pinned(z.read(REGION),SOURCE))
        after,new=read(pinned(p.read(REGION),TARGET))
        old_cols={v[::2] for v in old}
        cols={v[::2] for v in new} - old_cols
        req(all(new.get(k)==v for k,v in old.items()) and
            all(v[::2] in cols for v in new.keys()-old.keys()),'previous world occupied cells changed')
        req((len(after)-len(before),len(new)-len(old),len(cols))==DELTAS and
            sum(after[k]==v for k,v in before.items())==143,'unexpected Rainwake footprint')
        r['regions'][REGION]={'chunks':len(after),'dry_blocks':len(new),'sha256':TARGET}
        for name,delta in zip(('terrain_chunks','dry_blocks','dry_columns'),DELTAS):
            r[name]+=delta
        r['private_added_fields'].append({'name':'Rainwake Scarp','region':REGION,'saved_columns':DELTAS[-1]})
        rows=[(n,p.read(n) if n==REGION else z.read(n)) for n in sorted(r['regions'])]
        req(all(digest(raw)==r['regions'][n]['sha256'] for n,raw in rows),'unexpected base region pin')
        with ZipFile(dest,'x') as out:
            for name,raw in rows:
                zip_item(out,name,raw)
            zip_item(out,RECEIPT,json.dumps(r,indent=2,sort_keys=True).encode()+b'\n')
            zip_item(out,'README.txt',b'ORIGINS private ten-field Anvil geometry, no runtime or player data.\n')
    return {'base':HOST,'overlay':OVERLAY,'archive':digest(dest.read_bytes()),'replacement':REGION,
            'unchangedRegions':41,'savedColumns':r['dry_columns'],'dryBlocks':r['dry_blocks'],
            'chunks':r['terrain_chunks'],'nativeGameplayVerified':False}


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for n in ('base','overlay','destination'):
        cli.add_argument(n,type=Path)
    a=cli.parse_args()
    print(json.dumps(compose(a.base,a.overlay,a.destination),indent=2))
