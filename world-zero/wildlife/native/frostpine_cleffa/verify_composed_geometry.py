"""Exact F011 geometry in the late composed Articuno candidate, no admission."""
from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(W/p) for p in ('','wildlife','continental','qa','platform')]
from audit_counterpart_habitats import AIR,chunk_payload,parse_chunk
from outwash_starter_habitats import sense
ARCHIVE="e993a7348ad6efa087432d34cc76c6fa9ea31a81c3a65ffb6c7af13aaf74e2b0"
REGION="3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f"
def verify(archive):
    if sha256(archive.read_bytes()).hexdigest()!=ARCHIVE:raise ValueError("wrong composed archive")
    with ZipFile(archive) as z:raw=z.read('region/r.-3.-1.mca')
    if sha256(raw).hexdigest()!=REGION:raise ValueError("wrong exact Frostpine region")
    @lru_cache(None)
    def chunk(cx,cz):return parse_chunk(chunk_payload(raw,cx,cz),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True)
    def actual(x,y,z):return chunk(x//16,z//16).get((x%16,y,z%16),AIR)
    d=json.loads((W/'qa/evidence/Frostpine-Native-Cleffa-Clear-Night-Offline.json').read_text())['exactCurrentLocalGeometry']
    x,y,z=d['bed'];pad=[((i,y,j),'minecraft:calcite') for i in range(x-1,x+2) for j in range(z-1,z+2)]
    route=[(tuple(x['position']),x['floor']) for x in d['allOriginalRouteTreadsAndOpenSkyOnCurrentArchive']]
    treads=dict(pad+route)
    for (x,y,z),m in treads.items():
        if actual(x,y-1,z)!=m or any(actual(x,y+i,z)!=AIR for i in range(3)):raise ValueError("changed signed tread")
        if any(actual(x,h,z)!=AIR for h in range(y,320)):raise ValueError("changed open sky")
    rays=sense(tuple(d['lookout']),tuple(d['bed']))[1]
    if any(actual(*p)!=AIR for p in rays):raise ValueError("changed exact eye ray")
    for x,y,z in (tuple(d['bed']),):
        for cx in range((x-8)//16,(x+8)//16+1):
            for cz in range((z-8)//16,(z+8)//16+1):chunk(cx,cz)
    return dict(archive=ARCHIVE,region=REGION,bed=d['bed'],lookout=d['lookout'],
                treads=[(*p,m) for p,m in treads.items()],rayCells=rays,strictTreads=len(treads),routeEdges=19,
                openSkyColumns=len(treads),nativeObserved=False,installed=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True)
    print(json.dumps(verify(p.parse_args().archive),indent=2))
