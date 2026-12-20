"""Exact canonical-only descriptor/policy export for typed native read-only capacity checks."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys

WORLD=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(WORLD/'wildlife'))
from drop_item_registry import Registry, canonical, RUNTIME_PIN
CATALOG_PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2"


def export(catalog,runtime):
    if sha256(catalog).hexdigest()!=CATALOG_PIN:raise ValueError("exact canonical source required")
    registry=Registry(catalog,runtime)
    rows={}
    for native in sorted(registry.canonical):
        names,digest=registry.policy(native).exact_mapping()
        if digest in rows or len(names)!=2:
            raise ValueError('invalid exact policy indexing')
        rows[digest]=dict(species=native,identities=sorted(names.values()))
    items={k:row.native_stack() for k,row in registry.items.items() if row.origin=='canonical'}
    if len(items)!=136 or len(rows)!=77 or {i for row in rows.values() for i in row['identities']}!=set(items):
        raise ValueError('canonical delivery coverage changed')
    return canonical(dict(schema='origins/drop-capacity-preflight/1',catalog=CATALOG_PIN,runtime=RUNTIME_PIN,
                          items=items,policies=rows))+b'\n'


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','runtime','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    data=export(a.catalog.read_bytes(),a.runtime.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    print(sha256(data).hexdigest())
