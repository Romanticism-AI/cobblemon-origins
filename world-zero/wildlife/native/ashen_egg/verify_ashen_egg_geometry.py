"""Read only signed Ashen Crown geometry to witness both historical contact pads."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from math import dist
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'continental'))
from ashen_crown_rekindling_apse import DAIS,HOST,REGION,RC,first,read
from rimecross_valley import distances,floors

NATIVE='8ff2b133cddda3ec0241ea38c271b75afc7320c0c41ea5baa17d98dddf851126'
APSE='eb7c7ef9946f74050d54ecdc0c4c91843fda706a595daa71dddf0ed29c9e52c9'
APSE_REGION='8d50f9f36d6c3b4c395242a2378efc89658ef416e02fa77914949cc2fbe81812'
PADS=(((201,161,2146),'obsidian'),((201,161,2148),'blackstone'))


def need(ok,why):
    if not ok:raise ValueError(why)


def pinned(path,digest,region):
    need(sha256(path.read_bytes()).hexdigest()==digest,'Wrong exact Ashen Crown archive')
    with ZipFile(path) as z:
        raw=z.read(REGION)
    need(sha256(raw).hexdigest()==region,'Wrong exact Ashen Crown region')
    return read(raw,RC)[1]


def inspect(blocks):
    seat=(195,161,2141)
    steps=distances(blocks,floors(blocks),seat)
    # Vacuum/air, real floor and plinth together. Two eye envelopes
    # inside the candidate permit require the exposed calcite to be first.
    need(blocks.get(DAIS)=='calcite' and blocks.get((204,161,2147))=='polished_tuff'
         and (204,163,2147) not in blocks,'Expected exact empty historic dais, not an egg entity')
    counts=[]
    for (x,y,z),floor in PADS:
        k=x,y,z
        need(k in steps and blocks.get((x,y-1,z))==floor and
             all((x,y+h,z) not in blocks for h in (0,1)),'Signed dry approach or pad changed')
        probes=0
        for dx,dz in product((-.29,0,.29),repeat=2):
            src=x+.5+dx,y+1.62,z+.5+dz
            for off in ((.5,.5,.5),(.1,.5,.6),(.2,.65,.2)):
                aim=tuple(q+h for q,h in zip(DAIS,off))
                need(dist(src,aim)<4.25 and first(blocks,src,aim)==DAIS,'Existing clear calcite first-hit was occluded')
                probes+=1
        counts.append((steps[k],probes))
    return counts


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('host',type=Path)
    p.add_argument('--apse',type=Path)
    a=p.parse_args()
    old=pinned(a.host,HOST,NATIVE)
    x=inspect(old)
    if a.apse:need(inspect(pinned(a.apse,APSE,APSE_REGION))==x,'Apse altered reading')
    bad=dict(old);bad[202,162,2146]='basalt'
    try:inspect(bad)
    except ValueError as e:need('first-hit was occluded' in str(e),'Wrong negative result')
    else:raise SystemExit('Occluded ray did not fail')
    print('Ashen dry pad route distances and first-hit samples:',x,'same on requested variants; blocking mutation refused.')
