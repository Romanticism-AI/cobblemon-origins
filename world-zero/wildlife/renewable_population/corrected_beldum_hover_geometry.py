"""Independent OFF native hover geometry for canonical non-walking F034.
Reads exact Anvil evidence and released Cobblemon species, not a dry landing
proxy; no spawning, movement, battle, capture, reward or policy repin.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import itertools,json,math,sys
W=Path(__file__).resolve().parents[2];E=W/'qa/evidence'
sys.path[:0]=[str(W/p) for p in ('qa','continental','platform','wildlife/renewable_population')]
from verify_signed_population_late_commercial_map import geom
from corrected_woodland_flight_corridors import sweep
from macro_water_species_candidates import air
ARCHIVE='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
LATE='5e50ecb45dafbf59c7492bdf8e80b737963c78fbcab5bf3b340c9910ee115ac4'
ROTATION='9a80624560badcc794f7a912c0cf2d554f13103c5d931717a87025bfee65ccb0'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
def h(b):return sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def raw(p,sha):
 b=p.read_bytes();need(h(b)==sha,'wrong exact '+p.name);return b
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def samples(a,b,per):
 count=max(1,math.ceil(math.dist(a,b)*per))
 return [tuple(a[j]+(b[j]-a[j])*i/count for j in range(3)) for i in range(count+1)]
def voxel_ray(a,b):
 # Conservative exact voxel crossings via all parametric axis grid planes.
 # Include adjacent voxels at crossing ties; no gap between finite samples.
 ts={0.0,1.0}
 for i in range(3):
  d=b[i]-a[i]
  if abs(d)<1e-12:continue
  for k in range(math.floor(min(a[i],b[i]))+1,math.ceil(max(a[i],b[i]))):
   t=(k-a[i])/d
   if 0<t<1:ts.add(t)
 ts=sorted(ts);pts=[*ts,*((t+u)/2 for t,u in zip(ts,ts[1:]))];out=set()
 for t in pts:
  q=[a[i]+(b[i]-a[i])*t for i in range(3)]
  out.update(itertools.product(*[(round(v)-1,round(v)) if abs(v-round(v))<1e-9 else (math.floor(v),) for v in q]))
 return out
def build(archive,mod):
 raw(archive,ARCHIVE);raw(mod,MOD)
 old=json.loads(raw(E/'Dec22-Macro-Late-Species-Static-OFF.json',LATE));rotation=json.loads(raw(E/'Seventy-Two-Rotation-Ecology-Candidates-OFF.json',ROTATION))
 rows={r['family']:r for r in rotation['rows']};q=next(r for r in old['rows'] if r['family']=='F034')
 body=rows['F034'];dreepy=rows['F040']
 need(q['nativeFlyOnlyHeld'] and not q['staticGroundCandidate'] and q['canonical']['district']=='Thunderhead Divide' and q['canonical']['level']=='10','canonical Beldum lineage')
 width=body['declaredBody']['conservativeWidth'];height=body['declaredBody']['conservativeHeight']
 with ZipFile(mod) as cz,ZipFile(archive) as az:
  cell,_,_=geom(az)
  for r in (body,dreepy):
   sp=cz.read(r['speciesNativePath']);need(h(sp)==r['speciesNativeSha256'],'wrong stock species')
   s=json.loads(sp);need(s['behaviour']['moving']['fly']['canFly'] is True and s['behaviour']['moving']['walk']['canWalk'] is False,'cannot force walking hover')
  for xyz,state in q['exactBodyAndSupportRaw']:need(cell(tuple(xyz))==state,'historical bed evidence changed')
  obs=tuple(q['nativeObserver']);eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5)
  bed=tuple(q['nativeBed']);need(bed==(1783,133,-614) and obs==(1788,133,-609),'wrong reviewed seats')
  obs_raw=[(p,cell(p)) for p in [(obs[0],obs[1]-1,obs[2]),obs,(obs[0],obs[1]+1,obs[2])]]
  need(obs_raw[0][1]['Name']=='minecraft:andesite' and all(air(s) for _,s in obs_raw[1:]),'actual observer unsafe')
  start=(1783.5,134.5,-613.5);high=(1783.5,135.5,-613.5)
  points=[start,high,(1779.5,135.5,-609.5),(1787.5,135.5,-617.5),high,start]
  sweeps=[sweep(a,b,width,height) for a,b in zip(points,points[1:])];cells=set().union(*sweeps)
  below={(x,y-1,z) for x,y,z in cells}-cells
  need(len(cells)==163 and len(below)==81 and all(air(cell(p)) for p in cells|below),'actual hover volume or noncontact layer missing')
  rays=set();ray_count=0;distances=[]
  for a,b in zip(points,points[1:]):
   for p in samples(a,b,4):
    target=(p[0],p[1]+height*.5,p[2]);d=math.dist(eye,target);distances.append(d)
    ray=voxel_ray(eye,target)
    need(2.5<=d<=12 and all(air(cell(v)) for v in ray),'actual observer lost hover ray')
    rays|=ray;ray_count+=1
  need(ray_count==105,'unexpected observation sample count')
  all_cells=cells|below|rays;raw_cells=[[list(p),cell(p)] for p in sorted(all_cells)]
  return {'schema':'origins/corrected-beldum-hover-geometry/1','geometry':ARCHIVE,'sourceHistoricalLate':LATE,'sourceRotation':ROTATION,'releasedCobblemon':MOD,'nativePopulationApproved':False,'nativeActive':0,'nativeHoverContainmentApproved':False,'stage33AuthorityRepinned':False,'signedPopulationPolicyChanged':False,'samePhysicalSeatNoAdditionalConcurrency':True,'rows':[{'family':'F034','species':'cobblemon:beldum','realm':'Zapdos','district':'Thunderhead Divide','site':'Thunderfault Stones','level':10,'historicalDryBed':bed,'historicalDryBedNotSpawnSeat':True,'nativeSpeciesSha256':body['speciesNativeSha256'],'stockFly':True,'stockWalk':False,'width':width,'height':height,'observerFeet':obs,'observerEye':eye,'observerRaw':obs_raw,'start':start,'waypoints':points[1:],'alwaysAirborne':True,'landingAllowed':False,'nominalRise':1.0,'airWitnessCells':sorted(cells),'minimumBelowAirWitnessCells':sorted(below),'sweptAirVoxelCount':len(cells),'belowBodyClearanceVoxelCount':len(below),'sampledRayCount':ray_count,'rayDistanceRange':[min(distances),max(distances)],'observerRayCells':sorted(rays),'allExactRawCells':raw_cells,'allExactRawSha256':h(canon(raw_cells)),'geometryCandidate':True,'runtimeActivated':False},{'family':'F040','species':'cobblemon:dreepy','realm':'Zapdos','district':'Thunderhead Divide','level':10,'stockFly':True,'stockWalk':False,'nativeSpeciesSha256':dreepy['speciesNativeSha256'],'geometryCandidate':False,'reason':'No independent authored sheltered storm-worn ruin volume or withdrawal proof; do not borrow Thunderfault Stones or force dry landing.'}]}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mod',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=build(a.archive,a.mod);a.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:r['rows'][0][k] for k in ('sweptAirVoxelCount','belowBodyClearanceVoxelCount','sampledRayCount','rayDistanceRange')})
