"""Independent OFF Dreepy in existing Thunderhead Weatherhouse, never lands.
Exact current Anvil and released nonwalking stock model, not Beldum aliases.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import itertools,json,math
from fractions import Fraction as F
from corrected_beldum_hover_geometry import ARCHIVE,MOD,ROTATION,E,raw,need,h,canon,sweep,air,geom,samples,voxel_ray
def exact_sweep(a,b,L,U):
 a,b=[tuple(F(str(v)) for v in p) for p in (a,b)];d=tuple(v-u for u,v in zip(a,b));out=set()
 for q in itertools.product(*(range(math.floor(min(a[i],b[i])+L[i])-1,math.floor(max(a[i],b[i])+U[i])+1) for i in range(3))):
  lo,hi=F(0),F(1)
  for u,v,k,l,r in zip(a,d,q,L,U):
   left=F(k)-r;right=F(k+1)-l
   if v==0:
    if not left<=u<=right:break
   else:
    x0,x1=(left-u)/v,(right-u)/v;lo=max(lo,min(x0,x1));hi=min(hi,max(x0,x1))
  else:
   if lo<=hi:out.add(q)
 return out
def rational_route_samples(points):
 result=set()
 for a,b in zip(points,points[1:]):
  aa,bb=[tuple(F(str(v)) for v in p) for p in (a,b)];n=max(1,math.ceil(sum(abs(x-y) for x,y in zip(aa,bb))*4))
  result|={tuple(aa[j]+(bb[j]-aa[j])*F(i,n) for j in range(3)) for i in range(n+1)}
 return result
def build(archive,mod):
 raw(archive,ARCHIVE);raw(mod,MOD);registry=json.loads(raw(E/'Seventy-Two-Rotation-Ecology-Candidates-OFF.json',ROTATION));row=next(r for r in registry['rows'] if r['family']=='F040')
 width=row['declaredBody']['conservativeWidth'];height=row['declaredBody']['conservativeHeight']
 with ZipFile(archive) as az,ZipFile(mod) as cz:
  meta=json.loads(az.read('geometry-receipt.json'))['composition']['zapdosStormShelterLandmarks']
  s=meta['sites']['Thunderhead Weatherhouse'];old=s['candidateStaticSites']['F040'];other=s['candidateStaticSites']['F041']
  need(tuple(old['bed'])==(1763,133,-680) and tuple(old['observer'])==(1763,133,-674) and old['level']==10 and not old['runtimeActivated'] and not old['aerialApproval'] and tuple(other['bed'])==(1773,133,-680),'exact authored separate weatherhouse beds')
  species=cz.read(row['speciesNativePath']);need(h(species)==row['speciesNativeSha256'],'wrong released Dreepy')
  q=json.loads(species);need(q['behaviour']['moving']['fly']['canFly'] and q['behaviour']['moving']['walk']['canWalk'] is False,'stock Dreepy cannot walk')
  cell,_,_=geom(az);bed=tuple(old['bed']);obs=tuple(old['observer']);eye=(1763.5,134.62,-673.5)
  support=(bed[0],bed[1]-1,bed[2]);need(cell(support)=={'Name':'minecraft:andesite'},'historical substrate not retained')
  obsraw=[(p,cell(p)) for p in [(obs[0],obs[1]-1,obs[2]),obs,(obs[0],obs[1]+1,obs[2])]];need(obsraw[0][1]=={'Name':'minecraft:andesite'} and all(air(v) for _,v in obsraw[1:]),'native dry observer unsafe')
  start=(1763.5,134.5,-679.5);high=(1763.5,135.5,-679.5);ps=[start,high,(1763.5,135.5,-682.5),(1760.5,135.5,-677.5),high,start]
  rect=set().union(*(sweep(a,b,width,height) for a,b in zip(ps,ps[1:])))
  exact=set().union(*(exact_sweep(a,b,(-F(1,2),-F(1,4),-F(1,2)),(F(1,2),F(3,4),F(1,2))) for a,b in zip(ps,ps[1:])))
  lower=set().union(*(exact_sweep(a,b,(-F(1,2),-F(1),-F(1,2)),(F(1,2),-F(1,2),F(1,2))) for a,b in zip(ps,ps[1:])))
  cells=rect|exact;below=(lower|{(x,y-1,z) for x,y,z in rect})-cells
  need((len(exact),len(lower-exact),len(rect),len(cells),len(below))==(73,32,49,83,37) and all(air(cell(p)) for p in cells|below),'actual strengthened separate Dreepy hover air not retained')
  need(all(p[0]<1768 for p in cells|below),'cannot overlap separate Duskull chamber')
  rays=set();roof=set();distances=[];count=0
  def prove_roof(x,y,z):
   r=[(x,yy,z) for yy in range(y,y+6) if not air(cell((x,yy,z)))]
   need(r and cell(r[0])['Name'] in ('minecraft:polished_tuff','minecraft:stone_bricks','minecraft:tuff_bricks'),'actual shelter roof lost over hover path');roof.add(r[0])
  for p in rational_route_samples(ps):
   target=(float(p[0]),float(p[1]+F(1,4)),float(p[2]));d=math.dist(eye,target);distances.append(d);ray=voxel_ray(eye,target);prove_roof(math.floor(p[0]),math.ceil(p[1]+F(1,2)),math.floor(p[2]))
   need(2.5<=d<=12 and all(air(cell(v)) for v in ray),'actual observer lost Dreepy hover ray');rays|=ray;count+=1
  # Every crossed center column (including ties/closed plane adjacent cells)
  # has a real overhead roof, not only the finite observer-ray samples.
  center_cells=set().union(*(voxel_ray(a,b) for a,b in zip(ps,ps[1:])))
  for x,y,z in center_cells:prove_roof(x,y+1,z)
  need(count==68 and len(roof)==14,'strengthened actual Dreepy continuous roof')
  rawcells=[[list(p),cell(p)] for p in sorted(cells|below|rays|roof|{support})]
  return {'schema':'origins/corrected-dreepy-hover-geometry/2','supersedesSampledOnly':'cda7867b1c23259e561b27375d0c036932b0e78547d5f5d4f35037cd921ec539','geometry':ARCHIVE,'sourceRotation':ROTATION,'releasedCobblemon':MOD,'nativePopulationApproved':False,'nativeActive':0,'nativeHoverContainmentApproved':False,'stage33AuthorityRepinned':False,'signedPopulationPolicyChanged':False,'samePhysicalSeatNoAdditionalConcurrency':True,'row':{'family':'F040','species':'cobblemon:dreepy','realm':'Zapdos','district':'Thunderhead Divide','site':'Thunderhead Weatherhouse','level':10,'historicalDryBed':bed,'otherDuskullBed':other['bed'],'historicalDryBedNotSpawnSeat':True,'nativeSpeciesSha256':row['speciesNativeSha256'],'stockFly':True,'stockWalk':False,'width':width,'height':height,'observerFeet':obs,'observerEye':eye,'observerRaw':obsraw,'start':start,'waypoints':ps[1:],'alwaysAirborne':True,'landingAllowed':False,'nominalRise':1.0,'airWitnessCells':sorted(cells),'minimumBelowAirWitnessCells':sorted(below),'sweptAirVoxelCount':len(cells),'belowBodyClearanceVoxelCount':len(below),'sampledRayCount':count,'sampledShelterRoofCount':count,'exactRationalSweptAirVoxelCount':len(exact),'exactRationalBelowAirCount':len(lower-exact),'runtimeConservativeRectangularSweepCount':len(rect),'continuousCenterRoofColumnCount':len(center_cells),'rayDistanceRange':[min(distances),max(distances)],'observerRayCells':sorted(rays),'actualRoofRaw':[[list(p),cell(p)] for p in sorted(roof)],'allExactRawCells':rawcells,'allExactRawSha256':h(canon(rawcells)),'geometryCandidate':True,'withdrawalRouteIndependentReviewRequired':True,'runtimeActivated':False}}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mod',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=build(a.archive,a.mod);a.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:r['row'][k] for k in ('sweptAirVoxelCount','belowBodyClearanceVoxelCount','sampledRayCount','sampledShelterRoofCount','rayDistanceRange')})
