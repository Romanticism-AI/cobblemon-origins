"""Merged native runtime and exact closed-slab Rimeveil hover geometry OFF.
Single-mouth actual screened glacial cavity; never a normal walking spawn.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import json,math
from corrected_beldum_hover_geometry import ARCHIVE,MOD,ROTATION,E,raw,need,h,canon,sweep,air,geom,voxel_ray
from corrected_dreepy_hover_geometry_v2 import exact_sweep,rational_route_samples
WORLD='abc9102a13dd898068a896138329006268c28acca821549ec2002e76b2b2efdc'
OLD='e098344894d34d73cbf38d69bc75b9e671b613b484c84425b92ed4f1de4eb391'
def build(archive,mod,withdrawal):
 raw(archive,ARCHIVE);raw(mod,MOD);world=json.loads(raw(withdrawal,WORLD));old=json.loads(raw(E/'Rimeveil-Grotto-Offline.json',OLD));registry=json.loads(raw(E/'Seventy-Two-Rotation-Ecology-Candidates-OFF.json',ROTATION));r=next(r for r in registry['rows'] if r['family']=='F015')
 need(world['archive']==ARCHIVE and world['family']=='F015' and not world['nativeActivation'] and not world['nativeSpawnApproved'] and not world['nativeAggressionApproved'] and world['actualDryNormalEntranceUnique'] and not world['actualDistinctIndependentExit'] and world['actualDryReciprocalSteps']==[10,19] and world['actualFirstScreenedHoverRayStep']==3 and world['actualOldLocalRawStatesExact']==42817,'independent actual Rimeveil withdrawal wrong')
 need(old['bedFeet']==world['actualOldFloorMarker'] and old['watchFeet']==world['actualPlayerDryObserver'] and not old['runtimeEnabled'],'legacy exact cavity lineage')
 points=[tuple(p) for p in world['actualHoverLoop']];need(points==[(-959.5,147.125,-2449.5),(-959.5,147.625,-2449.5),(-959.5,147.625,-2447.5),(-958.5,147.625,-2448.5),(-959.5,147.625,-2449.5),(-959.5,147.125,-2449.5)],'exact fractional hover route')
 width=r['declaredBody']['conservativeWidth'];height=r['declaredBody']['conservativeHeight']
 with ZipFile(archive) as az,ZipFile(mod) as cz:
  sp=cz.read(r['speciesNativePath']);need(h(sp)==r['speciesNativeSha256'],'released native Misdreavus differs')
  q=json.loads(sp);need(q['behaviour']['moving']['fly']['canFly'] and q['behaviour']['moving']['walk']['canWalk'] is False,'nonwalking Misdreavus only')
  cell,_,_=geom(az);bed=tuple(old['bedFeet']);obs=tuple(old['watchFeet']);eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);floor=(bed[0],bed[1]-1,bed[2]);need(cell(floor)=={'Name':'minecraft:tuff'},'actual historical cavity reference floor')
  rect=set().union(*(sweep(a,b,width,height) for a,b in zip(points,points[1:])))
  rational=set().union(*(exact_sweep(a,b,(-F(67,100),-F(12,100),-F(67,100)),(F(67,100),F(132,100),F(67,100))) for a,b in zip(points,points[1:])))
  low=set().union(*(exact_sweep(a,b,(-F(67,100),-F(1),-F(67,100)),(F(67,100),-F(1,2),F(67,100))) for a,b in zip(points,points[1:])))
  cells=rect|rational;below=(low|{(x,y-1,z) for x,y,z in rect})-cells
  need((len(rational),len(low-rational),len(rect),len(cells),len(below))==(36,18,40,40,20) and all(air(cell(p)) for p in cells|below) and rational=={tuple(v) for v in world['actualContinuousSweptBodyAir']} and low-rational=={tuple(v) for v in world['actualDistinctBelowBodyAir']},'independent exact native cavity swept clearance changed')
  rays=set();roof=set();d=[];count=0
  def checkroof(x,y,z):
   rr=[(x,yy,z) for yy in range(y,y+6) if not air(cell((x,yy,z)))];need(rr and cell(rr[0])['Name'] in ('minecraft:packed_ice','minecraft:andesite'),'actual cavity roof missing');roof.add(rr[0])
  for p in rational_route_samples(points):
   target=(float(p[0]),float(p[1]+F(3,5)),float(p[2]));ray=voxel_ray(eye,target);dist=math.dist(eye,target);need(2.5<=dist<=12 and all(air(cell(v)) for v in ray),'actual cavity eye ray blocked');rays|=ray;d.append(dist);count+=1
   checkroof(math.floor(p[0]),math.ceil(p[1]+F(6,5)),math.floor(p[2]))
  centers=set().union(*(voxel_ray(a,b) for a,b in zip(points,points[1:])))
  for x,y,z in centers:checkroof(x,y+1,z)
  # Independently partitioned world roof witnesses may include a different
  # roof column at exact boundaries; require their exact native states too.
  for p,s in world['actualRoofWitnesses']:need(cell(tuple(p))==s,'independent roof state changed');roof.add(tuple(p))
  need(count==26 and len(roof)==6 and len(centers)==6,'actual native closed centerline roof')
  rawcells=[[p,cell(p)] for p in sorted(cells|below|rays|roof|{floor})]
  return {'schema':'origins/corrected-misdreavus-hover-geometry/1','geometry':ARCHIVE,'sourceWithdrawal':WORLD,'sourceHistoricalCavity':OLD,'sourceRotation':ROTATION,'releasedCobblemon':MOD,'nativePopulationApproved':False,'nativeActive':0,'nativeHoverContainmentApproved':False,'nativeAggressionApproved':False,'stage33AuthorityRepinned':False,'signedPopulationPolicyChanged':False,'row':{'family':'F015','species':'cobblemon:misdreavus','realm':'Articuno','district':'Whiteout Roost','site':'Rimeveil Grotto','level':9,'historicalDryBed':bed,'historicalDryBedNotSpawnSeat':True,'nativeSpeciesSha256':r['speciesNativeSha256'],'stockFly':True,'stockWalk':False,'width':width,'height':height,'observerFeet':obs,'observerEye':eye,'start':points[0],'waypoints':points[1:],'alwaysAirborne':True,'landingAllowed':False,'nominalRise':.5,'airWitnessCells':sorted(cells),'minimumBelowAirWitnessCells':sorted(below),'sweptAirVoxelCount':len(cells),'belowBodyClearanceVoxelCount':len(below),'exactRationalSweptAirVoxelCount':len(rational),'exactRationalBelowAirCount':len(low-rational),'runtimeConservativeRectangularSweepCount':len(rect),'sampledRayCount':count,'rayDistanceRange':[min(d),max(d)],'observerRayCells':sorted(rays),'actualRoofRaw':[[p,cell(p)] for p in sorted(roof)],'continuousCenterRoofColumnCount':len(centers),'allExactRawCells':rawcells,'allExactRawSha256':h(canon(rawcells)),'actualReciprocalWithdrawalSteps':[10,19],'actualScreenedHoverStep':3,'singleNormalEntrance':True,'secondIndependentExit':False,'geometryCandidate':True,'runtimeActivated':False}}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mod',type=Path);p.add_argument('withdrawal',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=build(a.archive,a.mod,a.withdrawal);a.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:r['row'][k] for k in ('sweptAirVoxelCount','belowBodyClearanceVoxelCount','sampledRayCount','continuousCenterRoofColumnCount','actualReciprocalWithdrawalSteps')})
