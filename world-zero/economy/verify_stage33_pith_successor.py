"""Exact raw guards + local route proof over Pith four-block candidate."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','economy','continental','platform','qa','zapdos','moltres','articuno','wildlife/renewable_population')]
from stage33_pith_physical_successor import BASE,REGION,PACKET,ADD,local_proof,h,need,world
from galespine_lee_spall import records
from verify_leegrass_final_meadow import raw_states
from verify_early_nursery_world_combined import PROVIDER,SURVEY,LAYOUT
from verify_rimewood_pool_global import proof_slots
from verify_signed_population_late_commercial_map import geom
from verify_broad_corridor_landforms import SIGNED
FULL='cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1'
def verify(parent,candidate,signed,provider,survey,layout,coverage,legacy,policy,sources):
 need(tuple(h(p.read_bytes()) for p in (parent,candidate,signed,provider,survey,layout))==(BASE,FULL,SIGNED,PROVIDER,SURVEY,LAYOUT),'wrong exact Pith world and guard sources')
 route=local_proof(parent);need(route['allExternalDistancesExactlyPreserved'] and route['orderedPortalPairs']==7225,'exact local replacement route proof differs')
 xa,xb,za,zb=route['bounds'];inside=lambda p:xa<=p[0]<=xb and za<=p[2]<=zb
 wp=json.loads(signed.read_bytes())['candidateWaypoints'];need(all(not inside(r['feet']) for r in wp),'signed route destination inside modified local window')
 provider=json.loads(provider.read_bytes());survey=json.loads(survey.read_bytes());layout=json.loads(layout.read_bytes())
 with ZipFile(parent) as a,ZipFile(candidate) as b:
  before,after=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];r=after['composition']['articunoPithPhysicalBeds'];carry=dict(after['composition']);carry.pop('articunoPithPhysicalBeds')
  need(carry==before['composition'] and before['regions'].keys()==after['regions'].keys(),'earlier terrain receipt changed')
  different={n for n in before['regions'] if before['regions'][n]['sha256']!=after['regions'][n]['sha256']};need(different=={REGION},'unexpected modified region')
  old,new=[records(z.read(REGION)) for z in (a,b)];need(old.keys()==new.keys() and {i for i in old if old[i]!=new[i]}=={PACKET},'unexpected modified packet')
  aa,bb=raw_states(old[PACKET]),raw_states(new[PACKET]);need(all(bb.get(k)==v for k,v in aa.items()) and {world(k):v['Name'] for k,v in bb.items() if k not in aa}==ADD,'unexpected physical native raw difference')
  for n in before['regions']:
   if n==REGION:continue
   need(a.read(n)==b.read(n),'unrelated raw region bytes changed '+n)
  readOld=geom(a)[0];readNew=geom(b)[0];guards=set();nursery=set()
  for _,_,x,y,z,mat in provider['exactPhysicalStates']:
   p=(x,y,z);guards.add(p);need(readOld(p)==readNew(p) and readNew(p)['Name']==mat,'protected profession provider state changed')
  for realm,r in survey['realms'].items():
   for x,y,z in r['route']:
    for dy in (-1,0,1,2):
     p=x,y+dy,z;nursery.add(p);need(readOld(p)==readNew(p),'protected nursery route state changed')
   for n in r['nodes']:
    x,y,z=n['host'];sx,sy,sz=n['stance']
    for p in ((x,y,z),(x,y-1,z),(sx,sy-1,sz),(sx,sy,sz),(sx,sy+1,sz)):need(readOld(p)==readNew(p),'protected nursery plant physical socket changed')
  sockets={tuple(v['at']) for n in layout['nodes'] if n['materialOutput']=='cobblemon:red_apricorn' for v in n['states']};rays={tuple(p) for n in layout['nodes'] for p in n['rayAirCells']};need(all(readOld(p)==readNew(p)=={'Name':'minecraft:air'} for p in sockets|rays),'protected fruit/ray air changed')
  need(len(provider['exactPhysicalStates'])==276 and len(nursery)==1452 and len(sockets)==61 and len(rays)==20,'exact prior witness census differs')
  need(before['source_water']==after['source_water']==228 and before['terrain_chunks']==after['terrain_chunks']==52820 and after['dry_blocks']-before['dry_blocks']==4,'world census differs')
  mid=before['composition']['midCorridorLandformInfill']['realms'];early=before['composition']['earlyCorridorLandformInfill']['realms']
  need(all(not inside(p) for realm in mid for p in (mid[realm]['broadDestinations']|early[realm]['broadDestinations']).values()),'prior broad destination inside local replacement window')
 found,old,protected=proof_slots(candidate,coverage,legacy,policy,sources);need(len(found)==72 and protected==19141 and {tuple(r[k]) for r in found for k in ('bed','observer') if inside(r[k])}=={(-1295,105,-447)},'prior habitat raw/destination witness changed')
 return dict(schema='origins/stage33-pith-four-block-global-inheritance/1',archive=FULL,base=BASE,changedNativeBlocks=4,changedPackets=1,originalRawStatesPreserved=len(aa),unchangedNativeRegions=len(before['regions'])-1,exactLocalBoundaryPairs=route['orderedPortalPairs'],changedBoundaryDistances=0,exactFishingStandPortalDistances=True,priorHabitatRawCells=protected,priorHabitatEndpointsOutsideWindow=143,priorHabitatInsidePortalProof=1,providerGuards=276,nurseryRouteGuards=1452,cropSockets=61,rayCells=20,nativeWaterSources=228,priorSignedRouteDestinationsOutsideWindow=42,priorBroadDestinationOutsideWindow=18,inheritsParentGlobalRoutesOnlyAfterParentProof=True,runtimeActivated=False,stage33AuthorityRepinned=False)
if __name__=='__main__':
 a=ArgumentParser()
 for k in ('parent','candidate','signed','provider','survey','layout','coverage','legacy','policy'):a.add_argument(k,type=Path)
 a.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(a.parse_args())),sort_keys=True))
