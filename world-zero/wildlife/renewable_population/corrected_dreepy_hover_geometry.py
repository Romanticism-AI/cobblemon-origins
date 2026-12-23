"""Independent OFF Dreepy in existing Thunderhead Weatherhouse, never lands.
Exact current Anvil and released nonwalking stock model, not Beldum aliases.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,math
from corrected_beldum_hover_geometry import ARCHIVE,MOD,ROTATION,E,raw,need,h,canon,sweep,air,geom,samples,voxel_ray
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
  start=(1763.5,134.5,-679.5);high=(1763.5,135.5,-679.5);ps=[start,high,(1763.5,135.5,-682.5),(1760.5,135.5,-676.5),high,start]
  cells=set().union(*(sweep(a,b,width,height) for a,b in zip(ps,ps[1:])));below={(x,y-1,z) for x,y,z in cells}-cells
  need(len(cells)==57 and len(below)==28 and all(air(cell(p)) for p in cells|below),'actual separate Dreepy hover air not retained')
  need(all(p[0]<1768 for p in cells|below),'cannot overlap separate Duskull chamber')
  rays=set();roof=set();distances=[];count=0
  for a,b in zip(ps,ps[1:]):
   for p in samples(a,b,4):
    t=(p[0],p[1]+height*.5,p[2]);d=math.dist(eye,t);distances.append(d);ray=voxel_ray(eye,t);r=[]
    for y in range(math.ceil(p[1]+height),math.ceil(p[1]+6)):
     c=(math.floor(p[0]),y,math.floor(p[2]))
     if not air(cell(c)):r.append(c);break
    need(r and cell(r[0])['Name'] in ('minecraft:polished_tuff','minecraft:stone_bricks','minecraft:tuff_bricks'),'actual shelter roof lost over hover path')
    need(2.5<=d<=12 and all(air(cell(v)) for v in ray),'actual observer lost Dreepy hover ray')
    roof.add(r[0]);rays|=ray;count+=1
  need(count==69,'native Dreepy sample count')
  rawcells=[[list(p),cell(p)] for p in sorted(cells|below|rays|roof|{support})]
  return {'schema':'origins/corrected-dreepy-hover-geometry/1','geometry':ARCHIVE,'sourceRotation':ROTATION,'releasedCobblemon':MOD,'nativePopulationApproved':False,'nativeActive':0,'nativeHoverContainmentApproved':False,'stage33AuthorityRepinned':False,'signedPopulationPolicyChanged':False,'samePhysicalSeatNoAdditionalConcurrency':True,'row':{'family':'F040','species':'cobblemon:dreepy','realm':'Zapdos','district':'Thunderhead Divide','site':'Thunderhead Weatherhouse','level':10,'historicalDryBed':bed,'otherDuskullBed':other['bed'],'historicalDryBedNotSpawnSeat':True,'nativeSpeciesSha256':row['speciesNativeSha256'],'stockFly':True,'stockWalk':False,'width':width,'height':height,'observerFeet':obs,'observerEye':eye,'observerRaw':obsraw,'start':start,'waypoints':ps[1:],'alwaysAirborne':True,'landingAllowed':False,'nominalRise':1.0,'airWitnessCells':sorted(cells),'minimumBelowAirWitnessCells':sorted(below),'sweptAirVoxelCount':len(cells),'belowBodyClearanceVoxelCount':len(below),'sampledRayCount':count,'sampledShelterRoofCount':count,'rayDistanceRange':[min(distances),max(distances)],'observerRayCells':sorted(rays),'actualRoofRaw':[[list(p),cell(p)] for p in sorted(roof)],'allExactRawCells':rawcells,'allExactRawSha256':h(canon(rawcells)),'geometryCandidate':True,'withdrawalRouteIndependentReviewRequired':True,'runtimeActivated':False}}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mod',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=build(a.archive,a.mod);a.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:r['row'][k] for k in ('sweptAirVoxelCount','belowBodyClearanceVoxelCount','sampledRayCount','sampledShelterRoofCount','rayDistanceRange')})
