"""Independent full graph on composed mid-hunt and wet native region archive."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,sys
from compose_sanctuary_gathering_review import h,need,WORLD
sys.path.insert(0,str(WORLD/'economy'))
from verify_meltwater_physical_sources import WetGraph,SIGNED,STANCES,BOWL
from verify_stormfern_physical_hosts import inventory
from compact_realm_access_routes import REGION,OFF,PASSABLE
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from compare_landscape_routes import CENTRAL
CANDIDATE='e5058df14d43bfac22fe8a80359e12ae334547c23943db8b54af2d1c97027364'
LATE='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
CAPACITY='050782df22c3d157785c9c7565f1fea55e44c08cdedfcc57039760c89f26cb0a'
FANS='68cd2e4596de86fe3f2771a898f971aa4be11f64450424f68a9cbb364b4b636a'
ARCH='299b147cc79ccc688ad8a3191629c80b9e25c311483c7774561cff343fccd402'
PARITY='6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba'
STAGE='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
class Graph(WetGraph):
    def __init__(self,archive):
        need(h(archive.read_bytes()) in (CANDIDATE,LATE,CAPACITY,FANS,ARCH,PARITY),'wrong exact composed review')
        self.masks=[0];self.feet=[0];self.chunks={};unique={(0,0):0};flora=PASSABLE|{'minecraft:brown_mushroom'};self.water=set()
        with ZipFile(archive) as z:
            for name in z.namelist():
                m=REGION.fullmatch(name)
                if not m:continue
                rx,rz=map(int,m.groups())
                for i,p in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,
                        commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)},stormfern_hosts=(rx,rz)==(1,1),meltwater_sources=(cx,cz)==(-81,-28))
                    masks=[0]*256;forbidden=[0]*256
                    for (x,y,z0),v in vox.items():
                        col=x+16*z0
                        if v not in flora:masks[col]|=1<<(y+OFF)
                        if v=='minecraft:water':forbidden[col]|=1<<(y+1+OFF);self.water.add((cx*16+x,y,cz*16+z0))
                    ids=array('I')
                    for v,f in zip(masks,forbidden,strict=True):
                        a=unique.get((v,f))
                        if a is None:a=len(self.masks);unique[v,f]=a;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1)&~f)
                        ids.append(a)
                    self.chunks[cx,cz]=ids
        need(self.water==BOWL,'wrong native water roster')
def audit(geometry,signed,stage):
    selected=h(geometry.read_bytes());need(selected in (CANDIDATE,LATE,CAPACITY,FANS,ARCH,PARITY) and (h(signed.read_bytes()),h(stage.read_bytes()))==(SIGNED,STAGE),'wrong exact inputs')
    with TemporaryDirectory(prefix='origins-wet-mid-hosts-') as td,ZipFile(stage) as z:
        root=Path(td)
        for n in z.namelist():
            if '/datapacks/' in n and n.endswith('.zip'):(root/Path(n).name).write_bytes(z.read(n))
        physical=inventory(geometry,root)
    need(len(physical)==20 and sum(x['states'] for x in physical.values())==147 and all(not x['mismatches'] for x in physical.values()),'physical host mismatch')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=Graph(geometry);center=g.distances(CENTRAL,{tuple(w['feet']) for w in rows}|set(STANCES));count=0
    for realm in ('articuno','zapdos','moltres'):
        subset=[r for r in rows if r['realm']==realm];home=next(tuple(r['feet']) for r in subset if r['category']=='sanctuary');d=g.distances(home,{tuple(r['feet']) for r in subset})
        for r in subset:
            p=tuple(r['feet']);need((center[p],d[p])==(r['steps_from_archive'],r['steps_from_sanctuary']),'changed signed route '+r['name']);count+=2
    for x,y,z in g.water:
        c=g.chunks[x//16,z//16];need(not(g.feet[c[x%16+16*(z%16)]]&(1<<(y+1+OFF))),'water became a dry support')
    need(count==42 and len(g.chunks)==(16909 if selected==PARITY else 16898 if selected in (FANS,ARCH) else 16856) and all(p in center for p in STANCES),'wrong graph census or wet bank unreachable')
    return {'geometry':selected,'canonicalSignedRouteSource':SIGNED,'preservedSignedDistances':count,'exactPhysicalHostStates':147,'exactPhysicalSourceFunctions':20,'nativeChunks':len(g.chunks),'waterSources':len(g.water),'waterDryFeetForbidden':5,'bankRoutes':[[p,center[p]] for p in sorted(STANCES)],'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','signed','stage'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
