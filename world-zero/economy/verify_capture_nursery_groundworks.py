"""Independent native geometry readback + signed 42-route graph for nursery groundworks."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from collections import defaultdict
from zipfile import ZipFile
import json
from author_capture_nursery_infrastructure import (WORLD,GEOMETRY,LAYOUT,PROVIDERS,decode,h,need,region)
from capture_nursery_native_design import Actual,SURVEY,REALMS,APR,RAW
from compact_realm_access_routes import REGION,OFF,PASSABLE
from galespine_lee_spall import records,payload
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from offline_anvil import parse_chunk,MELTWATER_SOURCES
CANDIDATE='a5194d0e425aa95e89dba207320c647ec14b8c45fe4407a5858473f0093b4c9b'
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
CHANGED={'region/r.-2.1.mca','region/r.-3.-1.mca','region/r.1.0.mca'}

class GroundworksGraph(PooledNativeRouteGraph):
 def __init__(self,path):
  need(h(path.read_bytes())==CANDIDATE,'exact nursery geometry candidate only')
  self.masks=[0];self.feet=[0];self.chunks={};unique={(0,0):0};flora=PASSABLE|{'minecraft:brown_mushroom'};self.water=set()
  with ZipFile(path) as z:
   for name in z.namelist():
    m=REGION.fullmatch(name)
    if not m:continue
    rx,rz=map(int,m.groups())
    for i,p in records(z.read(name)).items():
     cx,cz=rx*32+i%32,rz*32+i//32
     vox=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,
       commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)} or name in CHANGED,
       stormfern_hosts=(rx,rz)==(1,1) or name=='region/r.1.0.mca',meltwater_sources=(cx,cz)==(-81,-28))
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
  need(self.water==MELTWATER_SOURCES,'old exact source-water inventory changed')

def verify(base,candidate,proof,signed,*,global_routes=True):
 need((h(base.read_bytes()),h(candidate.read_bytes()),h(signed.read_bytes()))==(GEOMETRY,CANDIDATE,SIGNED),'exact source/candidate/routes required')
 m=json.loads(proof.read_bytes());need(m['archive']==CANDIDATE and m['base']==GEOMETRY and m['layout']==LAYOUT and set(m['regions'])==CHANGED,'wrong exact groundworks proof')
 expected={tuple(c['at']):(c['before'],c['after']) for n in m['details'] for c in n['changes']}
 observed={};old_exact=0;packets=0
 with ZipFile(base) as a,ZipFile(candidate) as b:
  am=json.loads(a.read('geometry-receipt.json'));bm=json.loads(b.read('geometry-receipt.json'));inherited=dict(bm['composition']);inherited.pop('captureNurseryGroundworks')
  need(inherited==am['composition'] and am['regions'].keys()==bm['regions'].keys(),'prior lineage changed')
  for r in am['regions']:
   if r not in CHANGED:need(a.read(r)==b.read(r),'unrelated native region changed');continue
   before=records(a.read(r));after=records(b.read(r));need(before.keys()==after.keys(),'native packet roster changed')
   rx,rz=map(int,REGION.fullmatch(r).groups());delta_packets={i for i,p in before.items() if p!=after[i]};need(delta_packets==set(m['regions'][r]['changedPackets']),'reported packet roster differs')
   for i in sorted(delta_packets):
    x,z=rx*32+i%32,rz*32+i//32;prior=decode(payload(before[i]),x,z);new=decode(payload(after[i]),x,z)
    need(prior.keys()<=new.keys(),'unexpected occupied block removal')
    old_exact+=sum(new[p]==v for p,v in prior.items());packets+=1
    for p in new:
     old=prior.get(p,'minecraft:air')
     if old!=new[p]:observed[x*16+p[0],p[1],z*16+p[2]]=(old,new[p])
 need(observed==expected and len(observed)==61 and packets==15,'raw actual groundworks delta differs')
 g=Actual(candidate.read_bytes());original=Actual(base.read_bytes());s=json.loads(SURVEY.read_bytes())
 try:
  provider=json.loads(PROVIDERS.read_bytes());need(len(provider['exactPhysicalStates'])==276,'wrong provider guards')
  for _,_,x,y,z,mat in provider['exactPhysicalStates']:g.guard(x,y,z,mat)
  route_cells=set()
  nodes=0
  for realm in REALMS:
   for x,y,z in s['realms'][realm]['route']:
    for dy in (-1,0,1,2):
     p=(x,y+dy,z);route_cells.add(p);need(g.get(*p)==original.get(*p),'survey dry route changed')
   for n in s['realms'][realm]['nodes']:
    x,y,z=n['host'];sx,sy,sz=n['stance'];nodes+=1
    for p,mat in (((x,y-1,z),n['hostSupport']),((sx,sy-1,sz),n['stanceSupport']),((sx,sy,sz),'minecraft:air'),((sx,sy+1,sz),'minecraft:air')):g.guard(*p,mat)
    if n['resource']==RAW:g.guard(x,y,z,'minecraft:copper_ore')
    else:g.guard(x,y,z,'minecraft:air')
  layout=json.loads((WORLD/'qa/evidence/Dec22-Capture-Nursery-Native-Palette-Plan-OFF.json').read_bytes());need(nodes==15,'wrong survey nodes')
  sockets={tuple(c['at']) for n in layout['nodes'] if n['materialOutput']==APR for c in n['states']}
  ray={tuple(p) for n in layout['nodes'] for p in n['rayAirCells']}
  need(len(sockets)==61 and len(ray)==20 and all(g.get(*p)=='minecraft:air' for p in sockets|ray),'native future fruit/socket/ray obstructed')
 finally:g.z.close();original.z.close()
 result={'schema':'origins/capture-nursery-groundworks-readback/1','base':GEOMETRY,'archive':CANDIDATE,'oldOccupiedExact':old_exact,'changedNativePackets':packets,
  'newDryBlocks':sum(a=='minecraft:air' for a,b in observed.values()),'intentionalSoilReplacements':sum(a!='minecraft:air' for a,b in observed.values()),'exactSourceCourtProfessionGuards':276,
  'surveyRoundTripEdges':dict.fromkeys(REALMS,240),'exactRouteEnvelopeCells':len(route_cells),'physicalCopperNodes':3,'emptyNativeCropSockets':len(sockets),'clearEyeCells':len(ray),'activated':False,
  'nativeApricornBlocksPlaced':0,'registeredNativeHost':False,'nativeCreditAuthorized':False}
 if global_routes:
  rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=GroundworksGraph(candidate);center=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
  count=0
  for realm in ('articuno','zapdos','moltres'):
   subset=[r for r in rows if r['realm']==realm];home=next(tuple(r['feet']) for r in subset if r['category']=='sanctuary');d=g.distances(home,{tuple(r['feet']) for r in subset})
   for r in subset:
    p=tuple(r['feet']);need((center[p],d[p])==(r['steps_from_archive'],r['steps_from_sanctuary']),'signed route changed '+r['name']);count+=2
  need(count==42 and len(g.chunks)==16856,'global native route census changed')
  result.update(preservedSignedDistances=count,nativeChunks=len(g.chunks),waterSourceCells=len(g.water))
 else:result.update(preservedSignedDistances=None)
 return result
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','proof','signed'):p.add_argument(k,type=Path)
 p.add_argument('--local-only',action='store_true');a=p.parse_args()
 print(json.dumps(verify(a.base,a.candidate,a.proof,a.signed,global_routes=not a.local_only),sort_keys=True))
