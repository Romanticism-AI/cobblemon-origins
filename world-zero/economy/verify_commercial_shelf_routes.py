"""Exact Cook-aware global route audit with candidate-only dry shelf blocks."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json
from author_current_commercial_shelf import h,BASE,NAME,ADDITIONS,decode,need
from galespine_lee_spall import records,payload
from compact_realm_access_routes import REGION,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from forge_shelf_trial import FACES,STAND
CANDIDATE='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
class ShelfGraph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(h(archive.read_bytes()) in (BASE,CANDIDATE),'wrong native shelf geometry')
        self.masks=[0];self.feet=[0];self.chunks={};unique={0:0};flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                match=REGION.fullmatch(name)
                if not match:continue
                rx,rz=map(int,match.groups())
                for i,packet in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=decode(payload(packet),cx,cz,shelf=name==NAME)
                    masks=[0]*256
                    for (x,y,t),m in vox.items():
                        if m not in flora:masks[x+16*t]|=1<<(y+OFF)
                    ids=array('I')
                    for m in masks:
                        v=unique.get(m)
                        if v is None:
                            v=len(self.masks);unique[m]=v;self.masks.append(m);self.feet.append((m<<1)&~m&~(m>>1))
                        ids.append(v)
                    self.chunks[cx,cz]=ids
def verify(base,dst,signed):
    need((h(base.read_bytes()),h(dst.read_bytes()),h(signed.read_bytes()))==(BASE,CANDIDATE,SIGNED),'wrong exact inputs')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong waypoint count')
    with ZipFile(base) as a,ZipFile(dst) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'));inherited=dict(new['composition']);inherited.pop('qualificationShelf')
        need(inherited==old['composition'],'source composition overwritten')
        need(all(a.read(n)==b.read(n) for n in old['regions'] if n!=NAME),'non-shelf region changed')
        rx,rz=-4,-4;oldp=records(a.read(NAME));newp=records(b.read(NAME));delta={};oldexact=0
        need(oldp.keys()==newp.keys(),'chunk inventory changed')
        for i,p in oldp.items():
            if p==newp[i]:continue
            cx,cz=rx*32+i%32,rz*32+i//32;oldc=decode(payload(p),cx,cz);newc=decode(payload(newp[i]),cx,cz,shelf=True)
            need(all(newc.get(k)==v for k,v in oldc.items()),'old occupied native voxel changed');oldexact+=len(oldc)
            delta.update({(cx*16+x,y,cz*16+z):m for (x,y,z),m in newc.items() if (x,y,z) not in oldc})
        need(delta==ADDITIONS,'actual native delta differs')
    stances={STAND,*[row[1] for row in FACES]};oldg=ShelfGraph(base);before=oldg.distances(STAND,stances);del oldg
    g=ShelfGraph(dst);after=g.distances(STAND,stances);need(all(p in after for p in before),'qualification stance unreachable')
    c=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            p=tuple(w['feet']);need((c[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'global campaign route changed: '+w['name'])
    return dict(base=BASE,archive=CANDIDATE,oldOccupiedExact=oldexact,added=7,globalSignedDistances=42,oldQualificationRoutes=[(list(p),v) for p,v in sorted(before.items())],newQualificationRoutes=[(list(p),v) for p,v in sorted(after.items())],activated=False,nativePlayed=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','dst','signed'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True))
