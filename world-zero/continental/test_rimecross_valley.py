"""Rimecross geometry contracts, with optional exact archive reproduction."""
import argparse
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from rimecross_valley import GULLY, MORAINE, OLD_LIP, REGION, TOE, bounds, broken_rock, build, line


def model():
    a,b=[line(path) for path in (GULLY,MORAINE)]
    assert a[0]==TOE and a[-1]==b[-1] and b[0] in a
    assert OLD_LIP not in a and OLD_LIP not in b
    assert all(abs(x-u)+abs(z-v)==1 and abs(y-h)<=1
               for route in (a,b) for (x,y,z),(u,h,v) in pairwise(route))
    region=bounds()
    assert 70000<len(region)<80000
    assert all(p[::2] in region for p in (*a,*b))
    # Same noise function must not collapse into a repeating checker band.
    samples=[broken_rock(x,-777,19,124) for x in range(-1890,-1650)]
    assert min(samples)<-.3<.3<max(samples)
    assert samples[:80]!=samples[80:160]!=samples[160:]


def exact(host,mask,expected):
    with TemporaryDirectory() as t:
        d=Path(t);p=d/'candidate.zip';codec=d/'codec.zip'
        evidence=build(host,mask,p,codec)
        assert sha256(p.read_bytes()).hexdigest()==sha256(expected.read_bytes()).hexdigest()
        with ZipFile(p) as preview, ZipFile(codec) as audit:
            assert preview.read(REGION)==audit.read(REGION)
        assert evidence['newColumns']==72659 and evidence['reachableDryGround']==71818
        assert evidence['preservedReachableOldStances']==11991
        assert evidence['crossings']==[(OLD_LIP,TOE)]
        assert evidence['nativeClient'] is evidence['installed'] is evidence['newSpawns'] is False
    print('Rimecross V3 reproduced exactly; signed transitions, original regional distances, and codec bytes verified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--fixture',type=Path,nargs=3,metavar=('HOST','MASK','EXPECTED'))
    args=parser.parse_args()
    model()
    if args.fixture:exact(*args.fixture)
