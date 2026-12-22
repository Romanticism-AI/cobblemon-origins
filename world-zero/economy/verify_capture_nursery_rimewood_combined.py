"""Independent complete OFF combined-route/protected-witness audit."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json,sys
from compose_capture_nursery_rimewood_review import RIMEWOOD,CANDIDATE,GEOMETRY,CHANGED,h,need
from verify_capture_nursery_groundworks import WORLD,SIGNED
sys.path.insert(0,str(WORLD/'wildlife/renewable_population'))
from verify_rimewood_pool_global import proof_slots,SHORE,OBS,COVERAGE,OLD,OLD_POLICY
from offline_anvil import parse_chunk,MELTWATER_SOURCES,RIMEWOOD_POOL_SOURCES
from compact_realm_access_routes import REGION,OFF,PASSABLE
from galespine_lee_spall import records,payload
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from verify_signed_population_late_commercial_map import geom
from capture_ball_economy_review import SURVEY,REALMS,SURVEY_SHA
from capture_nursery_native_design import APR,RAW
COMBINED='564377487920d0320d994324ef255a5154a72afce8f6817ee5972a9bd99d4d26'
class CombinedGraph(PooledNativeRouteGraph):
 def __init__(self,path):
  need(h(path.read_bytes())==COMBINED,'exact combined candidate required')
  self.masks=[0];self.feet=[0];self.chunks={};self.water=set();unique={(0,0):0};flora=PASSABLE|{'minecraft:brown_mushroom'}
  with ZipFile(path) as z:
   for name in z.namelist():
    m=REGION.fullmatch(name)
    if not m:continue
    rx,rz=map(int,m.groups())
    for i,p in records(z.read(name)).items():
     cx,cz=rx*32+i%32,rz*32+i//32
     vox=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,
       commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)} or name in CHANGED,
       stormfern_hosts=(rx,rz)==(1,1) or name=='region/r.1.0.mca',
       meltwater_sources=(cx,cz)==(-81,-28),rimewood_pool_sources=(cx,cz)==(-105,-96))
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
  need(self.water==MELTWATER_SOURCES|RIMEWOOD_POOL_SOURCES,'separate exact water scopes changed')
def verify(rimewood,nursery,candidate,signed,coverage,old,old_policy,sources):
 need(tuple(h(p.read_bytes()) for p in (rimewood,nursery,candidate,signed,coverage,old,old_policy))==(RIMEWOOD,CANDIDATE,COMBINED,SIGNED,COVERAGE,OLD,OLD_POLICY),'exact combined source pins')
 provider=json.loads((WORLD/'qa/evidence/Final-Physical-Providers-33-OFF.json').read_bytes())
 layout=json.loads((WORLD/'qa/evidence/Dec22-Capture-Nursery-Native-Palette-Plan-OFF.json').read_bytes())
 survey=json.loads(SURVEY.read_bytes());need(h(SURVEY.read_bytes())==SURVEY_SHA,'survey pin')
 with ZipFile(rimewood) as a,ZipFile(nursery) as b,ZipFile(candidate) as c:
  am,bm,cm=(json.loads(z.read('geometry-receipt.json')) for z in (a,b,c))
  need(am['regions'].keys()==cm['regions'].keys() and len(cm['regions'])==55,'combined region roster')
  need({n for n in am['regions'] if a.read(n)!=c.read(n)}==CHANGED,'unexpected merged regions')
  need(all(b.read(n)==c.read(n) for n in CHANGED),'nursery region not exact')
  prior=geom(a)[0];current=geom(c)[0];route_cells=set()
  for _,_,x,y,z,mat in provider['exactPhysicalStates']:
   p=(x,y,z);need(prior(p)==current(p) and current(p)['Name']==mat,'protected physical court/profession guard')
  for realm,r in survey['realms'].items():
   for x,y,z in r['route']:
    for dy in (-1,0,1,2):
     p=(x,y+dy,z);route_cells.add(p);need(prior(p)==current(p),'nursery signed route envelope')
   for n in r['nodes']:
    x,y,z=n['host'];sx,sy,sz=n['stance']
    for p,m in (((x,y-1,z),n['hostSupport']),((sx,sy-1,sz),n['stanceSupport']),((sx,sy,sz),'minecraft:air'),((sx,sy+1,sz),'minecraft:air')):need(current(p)['Name']==m,'nursery stance/host support')
    need(current((x,y,z))['Name']==('minecraft:copper_ore' if n['resource']==RAW else 'minecraft:air'),'actual copper or fruit socket')
  sockets={tuple(v['at']) for n in layout['nodes'] if n['materialOutput']==APR for v in n['states']}
  ray={tuple(p) for n in layout['nodes'] for p in n['rayAirCells']}
  need(len(sockets)==61 and len(ray)==20 and all(current(p)=={'Name':'minecraft:air'} for p in sockets|ray),'crop sockets or eye corridor changed')
  need(cm['terrain_chunks']==16909 and cm['source_water']==113 and cm['dry_blocks']==49139745,'combined material census')
 found,previous,protected=proof_slots(candidate,coverage,old,old_policy,sources)
 print('72 raw site witnesses and 276 service/court guards passed; starting global native graph',file=sys.stderr,flush=True)
 g=CombinedGraph(candidate);rows=json.loads(signed.read_bytes())['candidateWaypoints']
 center=g.distances(CENTRAL,{tuple(w['feet']) for w in rows}|{(-1289,105,-441),(-1287,105,-440)})
 count=paths=0;pool={}
 for realm in REALMS:
  ww=[r for r in rows if r['realm']==realm.lower()];home=next(tuple(r['feet']) for r in ww if r['category']=='sanctuary')
  rr=[r for r in found if r['realm']==realm];targets={tuple(r['feet']) for r in ww}|{tuple(r[k]) for r in rr for k in ('bed','observer')}
  if realm=='Articuno':targets|={SHORE,OBS}
  d=g.distances(home,targets)
  for r in ww:
   p=tuple(r['feet']);need((center[p],d[p])==(r['steps_from_archive'],r['steps_from_sanctuary']),'signed route changed '+r['name']);count+=2
  for r in rr:
   b,o=tuple(r['bed']),tuple(r['observer']);p=previous[r['site']]
   need((d[b],d[o])==(p['homeToBed'],p['homeToObserver']),'home-to-habitat route changed '+r['site']);paths+=2
  if realm=='Articuno':pool={'shore':d[SHORE],'observer':d[OBS]}
 need((center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'original fishing path changed')
 for x,y,z in g.water:
  i=g.chunks[x//16,z//16][x%16+16*(z%16)];need(not(g.feet[i]&(1<<(y+1+OFF))),'water incorrectly treated as dry foot support')
 need(count==42 and paths==144 and len(g.chunks)==16909 and protected==19141,'combined route/witness census')
 return {'schema':'origins/capture-nursery-rimewood-combined-audit/1','archive':COMBINED,'rimewood':RIMEWOOD,'nursery':CANDIDATE,'nativeChunks':len(g.chunks),
  'protectedHabitatRawCells':protected,'physicalBeds':72,'byRealm':dict.fromkeys(REALMS,24),'homeToBedsAndObservers':paths,'preservedSignedDistances':count,
  'courtProfessionGuards':276,'nurseryRouteEnvelopeCells':len(route_cells),'emptyNativeCropSockets':61,'physicalCopperNodes':3,
  'waterSources':len(g.water),'waterForbiddenAsDryFooting':len(g.water),'poolHomeRoutes':pool,'originalFishingBankDistances':[1673,1670],
  'nativeApricornBlocksPlaced':0,'resourceCreditAuthorized':False,'runtimeActivated':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('rimewood','nursery','candidate','signed','coverage','old','old_policy'):p.add_argument(k,type=Path)
 p.add_argument('sources',type=Path,nargs=7)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True))
