"""Replay exact local top passage and refuse altered ownership/bank conditions."""
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from rhyolite_saddle import (MASK, NORTH, REGION, NATIVE, geometry, pinned, records,
    surface_window, top)
from sparse_world import parse_masks
from rimecross_valley import distances


def main(host,union,mask,candidate):
    owned=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    with ZipFile(host) as h,ZipFile(union) as u,ZipFile(candidate) as c:
        old=surface_window(records(h.read(REGION)))
        prior=surface_window(records(pinned(u.read(REGION),NATIVE)))
        native=surface_window(records(c.read(REGION)))
    new,lanes=geometry(prior,old,owned)
    assert prior|new==native and len({p[::2] for p in new})==52
    ground={k:{v+1} for k,v in top(native).items()}
    up=distances(native,ground,lanes[2][-1])
    down=distances(native,ground,lanes[2][0])
    assert up[lanes[2][0]]==down[lanes[2][-1]]==9
    assert sum(p[2]<NORTH for p in up)==1392
    assert up[-641,129,2224]==64
    for alt,msg in (({},'ownership'),(owned,'occupied tread')):
        before=dict(prior)
        if alt:before[-667,110,2258]='andesite'
        try:geometry(before,old,alt)
        except ValueError:pass
        else:raise AssertionError('Accepted mutation: '+msg)
    print('Exact 5x9 dry top-surface approach, 1,392 reachable terrace stances, and overlap/ownership mutations PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
