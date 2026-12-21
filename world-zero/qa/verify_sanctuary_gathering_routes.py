"""Exact combined habitat/resource geometry route and real physical host readback."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,sys
from compose_sanctuary_gathering_review import EXPECTED,ACREAGE_EXPECTED,PARENT,h,need,WORLD
sys.path.insert(0,str(WORLD/'economy'))
from verify_stormfern_physical_hosts import inventory
from compact_realm_access_routes import REGION,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
STAGE='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
class Graph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(h(archive.read_bytes()) in (EXPECTED,ACREAGE_EXPECTED),'exact combined map required')
        self.masks=[0];self.feet=[0];self.chunks={};unique={0:0};flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                m=REGION.fullmatch(name)
                if not m:continue
                rx,rz=map(int,m.groups())
                for i,p in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,
                        commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)},stormfern_hosts=(rx,rz)==(1,1))
                    masks=[0]*256
                    for (x,y,z0),v in vox.items():
                        if v not in flora:masks[x+16*z0]|=1<<(y+OFF)
                    ids=array('I')
                    for v in masks:
                        a=unique.get(v)
                        if a is None:a=len(self.masks);unique[v]=a;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1))
                        ids.append(a)
                    self.chunks[cx,cz]=ids
def audit(geometry,signed,stage):
    selected=h(geometry.read_bytes());need(selected in (EXPECTED,ACREAGE_EXPECTED) and (h(signed.read_bytes()),h(stage.read_bytes()))==(SIGNED,STAGE),'wrong exact geometry, route source or earlier native stage')
    with TemporaryDirectory(prefix='origins-combined-gather-shapes-') as td,ZipFile(stage) as z:
        root=Path(td)
        for n in z.namelist():
            if '/datapacks/' in n and n.endswith('.zip'):(root/Path(n).name).write_bytes(z.read(n))
        physical=inventory(geometry,root)
    need(len(physical)==20 and sum(x['states'] for x in physical.values())==147 and all(not x['mismatches'] for x in physical.values()),'physical host mismatch')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=Graph(geometry);center=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    count=0
    for realm in ('articuno','zapdos','moltres'):
        subset=[r for r in rows if r['realm']==realm]
        home=next(tuple(r['feet']) for r in subset if r['category']=='sanctuary')
        distances=g.distances(home,{tuple(r['feet']) for r in subset})
        for row in subset:
            p=tuple(row['feet'])
            need((center[p],distances[p])==(row['steps_from_archive'],row['steps_from_sanctuary']),'changed signed destination '+row['name']);count+=2
    need(count==42 and len(g.chunks)==(16799 if selected==ACREAGE_EXPECTED else 16757),'wrong global census')
    return {'geometry':selected,'canonicalSignedRouteSource':SIGNED,'preservedSignedDistances':count,'exactPhysicalHostStates':147,
            'exactPhysicalSourceFunctions':20,'nativeChunks':len(g.chunks),'oldCanonicalHostPredicateDifferences':36,
            'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','signed','stage'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),indent=2))
