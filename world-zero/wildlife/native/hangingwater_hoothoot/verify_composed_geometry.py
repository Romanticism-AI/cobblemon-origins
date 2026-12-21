"""Exact F013 one-cell perch and actual visible-to-occluded receiver route; no spawn approval."""
from argparse import ArgumentParser
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(W/p) for p in ('','wildlife','continental','qa','platform')]
from audit_counterpart_habitats import AIR,chunk_payload,parse_chunk
from outwash_starter_habitats import voxels_between
ARCHIVE='860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06'
PARENT='e993a7348ad6efa087432d34cc76c6fa9ea31a81c3a65ffb6c7af13aaf74e2b0'
REGION='70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9'
RELEASE='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
def need(x,msg):
    if not x:raise ValueError(msg)
def verify(archive,parent,mod):
    for path,digest in ((archive,ARCHIVE),(parent,PARENT),(mod,RELEASE)):
        need(sha256(path.read_bytes()).hexdigest()==digest,'wrong exact archive/parent/release')
    with ZipFile(archive) as z,ZipFile(parent) as prior:
        same={}
        for region in ('region/r.1.1.mca','region/r.-3.-1.mca','region/r.-2.1.mca','region/r.-4.-4.mca','region/r.2.0.mca','region/r.-4.-2.mca'):
            raw=z.read(region);need(raw==prior.read(region),'prior managed local region changed')
            same[region]=sha256(raw).hexdigest()
        raw=z.read('region/r.-4.-4.mca')
    need(sha256(raw).hexdigest()==REGION,'wrong local region')
    @lru_cache(None)
    def chunk(cx,cz):
        return parse_chunk(chunk_payload(raw,cx,cz),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True)
    def a(x,y,z):return chunk(x//16,z//16).get((x%16,y,z%16),AIR)
    bed=(-1675,102,-1635);route=[(-1669,100,-1624),(-1669,100,-1625),(-1670,100,-1625),(-1670,100,-1626)]
    for x,y,z in [bed,*route]:
        need(a(x,y-1,z)=='minecraft:andesite' and all(a(x,y+h,z)==AIR for h in range(3)),'changed exact tread')
    need(a(-1675,105,-1635)=='minecraft:calcite' and a(-1671,101,-1629)=='minecraft:andesite' and a(-1672,101,-1628)=='minecraft:andesite','changed cap/occluder')
    x,y,z=bed
    need(a(x-1,y,z)!='minecraft:air','perch no longer narrow')
    for cx in range((x-8)//16,(x+8)//16+1):
        for cz in range((z-8)//16,(z+8)//16+1):chunk(cx,cz)
    visible=[]; occluded=[]
    for i,(x,y,z) in enumerate(route):
        hits=set()
        for j in range(7):
            origin=(x+Fraction(1,2),y+Fraction(162,100),z+Fraction(1,2))
            target=(bed[0]+Fraction(1,2),bed[1]+Fraction(110+j*5,200),bed[2]+Fraction(1,2))
            ray=voxels_between(origin,target)
            first=next((v for v in ray if a(*v)!=AIR),None)
            hits.add(first)
            if not i:visible.extend(v for v in ray if v not in visible)
        need((None not in hits) if i else hits=={None},'changed visible/occluded bracket')
        if i:occluded.append(sorted(hits))

    with ZipFile(mod) as z:
        row=z.read('data/cobblemon/species/generation2/hoothoot.json')
        species=json.loads(row)
        need(species['name']=='Hoothoot' and species['implemented'] and species['hitbox']['width']==.7 and species['hitbox']['height']==1,'changed released body')
    return dict(archive=ARCHIVE,region=REGION,priorManagedLocalRegions=same,bed=bed,stand=route[0],treads=[(*p,'minecraft:andesite') for p in [bed,*route]],
                cap=[-1675,105,-1635,'minecraft:calcite'],occluders=[[-1671,101,-1629,'minecraft:andesite'],[-1672,101,-1628,'minecraft:andesite']],
                eyeClearCells=visible,subsequentOccluders=occluded,routeEdges=3,narrowBed=True,
                nativeSpeciesSha256=sha256(row).hexdigest(),runtimeObserved=False,installed=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','parent','mod'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();print(json.dumps(verify(a.archive,a.parent,a.mod),indent=2))
