"""Derive an exact disposable Vanilla-only walk stage. Nothing starts a game here."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from run_private_three_broad_fabric import inspect, TREAD, PIN
from stage_private_five_fields_fabric import WORLD, SOURCE, LEVEL, exact, dump, sha
from prepare import prepare


def stage(base, sealed, cache, tread, jar, out):
    exact(base,SOURCE)
    r,_=inspect(sealed,cache,tread)
    prepare(base,out,jar)
    packs=dict(r['canonicalPacks'])
    del packs['ORIGINS-Field-Signs-OFF.zip']
    for path,digest in r['regionHashes'].items():
        (out/WORLD/path).write_bytes(exact(sealed/WORLD/path,digest))
    assert sha((out/WORLD/'level.dat').read_bytes())==LEVEL
    assert {p.name:sha(p.read_bytes()) for p in (out/WORLD/'datapacks').iterdir()}==packs
    (out/'Redmantle-Lower-Dry-Tread.json').write_bytes(exact(tread,TREAD))
    (out/'Redmantle-Vanilla-Walk.json').write_bytes(dump(dict(
        sealed=PIN, geometry=r['geometrySha256'], regions=r['regionHashes'], packs=packs, tread=TREAD,
        base=SOURCE,level=LEVEL,server=sha((out/'server.jar').read_bytes()))))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('base','sealed','cache','tread','jar','out'):
        p.add_argument('--'+name,type=Path,required=True)
    stage(**vars(p.parse_args()))
