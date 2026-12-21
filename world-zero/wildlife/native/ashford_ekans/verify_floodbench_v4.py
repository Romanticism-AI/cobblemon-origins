"""Read-only exact sibling V4 adaptation; never treats old baseline and V4 as coinstalled."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import sys
from zipfile import ZipFile
WORLD=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(WORLD),str(WORLD/'wildlife'),str(WORLD/'continental'),str(WORLD/'qa'),str(WORLD/'platform')]
from ashford_lower_wash import NORTH,SOUTH,stance_graph,walk,reconstruct
from gustbreak_private_habitats import read_region
from outwash_starter_habitats import sense
ARCHIVE='9ba510028752f924a321832d5c49fd7173bbfc898de81540c1eb4ed245afd2e2'
REGION='bbbd71fb5b9dd8ad96a02e556a8a27beb84c7e4bc9b4c6ed89b48d8852e46423'
BED=(-1582,86,745)
STAND=(-1573,88,744)
def need(x,reason):
    if not x:raise ValueError(reason)
def verify(archive):
    need(sha256(archive.read_bytes()).hexdigest()==ARCHIVE,'exact V4 sibling required; not the baseline')
    with ZipFile(archive) as z:raw=z.read('region/r.-4.1.mca')
    need(sha256(raw).hexdigest()==REGION,'exact V4 local region required')
    b=read_region(raw,-4,1)
    q={p:v for p,v in b.items() if -1640<=p[0]<=-1520 and 690<=p[2]<=790}
    graph=stance_graph(q)
    parents,d=walk(q,graph,STAND)
    course=reconstruct(parents,BED)[::-1]
    blocked={p for p in d if dist(p,BED)<=4}
    pa,da=walk(q,graph,STAND,blocked);north=reconstruct(pa,NORTH)
    pb,db=walk(q,graph,STAND,blocked|set(north[1:]));south=reconstruct(pb,SOUTH)
    need((len(course)-1,len(north)-1,len(south)-1)==(10,54,49),'changed V4 path length')
    need(not set(north[1:])&set(south[1:]),'shared retreat after stand')
    _,nr=walk(q,graph,NORTH,blocked|set(south[1:]))
    _,sr=walk(q,graph,SOUTH,blocked|set(north[1:]))
    need(nr.get(STAND)==54 and sr.get(STAND)==49,'V4 opposite-blocked return differs')
    need(tuple(course[1:4])==((-1582,86,744),(-1581,86,744),(-1580,87,744)),'changed contact/exit')
    def tread(p):
        x,y,z=p;floor=b.get((x,y-1,z))
        need(floor in {'andesite','basalt','blackstone','smooth_basalt','terracotta','tuff','polished_tuff'}
             and not any((x,y+i,z) in b for i in range(3)),'changed floor/headroom')
        return floor
    def check_route(r):
        f=[]
        for i,p in enumerate(r):
            f.append(tread(p))
            if i:
                x,y,z=r[i-1];need(abs(x-p[0])+abs(z-p[2])==1 and abs(y-p[1])<=1,'nonreciprocal local edge')
        return f
    pad=[(x,86,z) for x in range(-1583,-1580) for z in range(744,747)]
    need(all(tread(p)=='tuff' for p in pad),'changed tuff bed')
    rays=[]
    for p in (STAND,*course[1:3]):
        length,ray=sense(p,BED);need(not any(x in b for x in ray),'blocked local eye ray')
        rays.append(round(length,3))
    return dict(archive=ARCHIVE,region=REGION,bed=BED,pad=pad,stand=STAND,
        course=course,north=north,south=south,courseFloors=check_route(course),northFloors=check_route(north),
        southFloors=check_route(south),uniqueFooting=len(set(course)|set(north)|set(south)|set(pad)),
        standFromBedDryEdges=10,northDryEdges=54,southDryEdges=49,independentReciprocal=True,
        eyeRays=rays,runtimeObserved=False,visualApproval=False,installed=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True)
    a=p.parse_args();print(json.dumps(verify(a.archive),indent=2))
