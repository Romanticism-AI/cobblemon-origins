"""Exact F041 east Weatherhouse candidate, separated from F040 west.
Rational continuous closed swept clearance AND complete eye-to-moving-target
ray triangle (not only sampled rays). Independent dry withdrawal. No native
spawn/flight/capture, original signed static policy not repinned.
"""
from argparse import ArgumentParser
from collections import deque
from fractions import Fraction as F
from itertools import product
from math import floor,ceil,hypot
from pathlib import Path
from zipfile import ZipFile
import json
from corrected_beldum_hover_geometry import ARCHIVE,MOD,ROTATION,E,raw,need,h,canon,air,geom
from late_cold_shore_habitats import wide
from main_route_rock_relief import solids,native_dry_graph
BED=(1773,133,-680);OBS=(1773,133,-674);OTHER=(1763,133,-680)
POINTS=((1773.5,134.5,-682.5),(1773.5,135.5,-682.5),(1775.5,135.5,-682.5),(1775.5,135.5,-681.5),(1773.5,135.5,-681.5),(1773.5,134.5,-682.5))
EYE=(1773.5,134.62,-673.5)
def q(p):return tuple(F(str(v)) for v in p)
def vox_sweep(a,b,lower,upper):
 d=tuple(v-u for u,v in zip(a,b));out=set()
 for xyz in product(*(range(floor(min(a[i],b[i])+lower[i])-1,floor(max(a[i],b[i])+upper[i])+1) for i in range(3))):
  lo,hi=F(0),F(1);valid=True
  for u,v,k,L,U in zip(a,d,xyz,lower,upper):
   left=F(k)-U;right=F(k+1)-L
   if v==0:
    if not left<=u<=right:valid=False;break
   else:
    x,y=(left-u)/v,(right-u)/v;lo=max(lo,min(x,y));hi=min(hi,max(x,y))
  if valid and lo<=hi:out.add(xyz)
 return out
def clip(poly,af,bf,cf):
 """Closed rational clipping a*u+b*v<=c, preserving boundary contacts."""
 if not poly:return []
 ans=[]
 for p,r in zip(poly,poly[1:]+poly[:1]):
  a=af*p[0]+bf*p[1]-cf;b=af*r[0]+bf*r[1]-cf
  if a<=0:ans.append(p)
  if (a<0<b) or (b<0<a):
   t=a/(a-b);ans.append((p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t))
  elif (a==0<b) or (b==0<a):ans.append(p if a==0 else r)
 return ans
def ray_triangle(eye,a,b):
 # Every point of a moving-target ray is inside a closed affine triangle.
 # Intersect each grid voxel with its exact 2D parametric simplex.
 d=tuple(v-u for u,v in zip(eye,a));e=tuple(v-u for u,v in zip(eye,b));out=set()
 for xyz in product(*(range(floor(min(eye[i],a[i],b[i]))-1,floor(max(eye[i],a[i],b[i]))+1) for i in range(3))):
  poly=[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]
  for i,k in enumerate(xyz):
   poly=clip(poly,d[i],e[i],F(k+1)-eye[i]);poly=clip(poly,-d[i],-e[i],eye[i]-F(k))
   if not poly:break
  if poly:out.add(xyz)
 return out
def path(graph,start,goal,blocked):
 todo=deque([start]);prev={start:None}
 while todo:
  p=todo.popleft()
  if p==goal:
   rev=[]
   while p is not None:rev.append(p);p=prev[p]
   return rev[::-1]
  for n in sorted(graph.get(p,())):
   if n not in prev and n not in blocked:prev[n]=p;todo.append(n)
 return []
def build(archive,mod):
 raw(archive,ARCHIVE);raw(mod,MOD);registry=json.loads(raw(E/'Seventy-Two-Rotation-Ecology-Candidates-OFF.json',ROTATION));row=next(r for r in registry['rows'] if r['family']=='F041')
 need(row['disposition']=='HELD_NATIVE_AERIAL_OR_HOVER_CONTAINMENT' and row['declaredBody']['conservativeWidth']==row['declaredBody']['conservativeHeight']==.8,'changed Duskull declared model')
 with ZipFile(archive) as az,ZipFile(mod) as cz:
  meta=json.loads(az.read('geometry-receipt.json'))['composition']['zapdosStormShelterLandmarks']['sites']['Thunderhead Weatherhouse']['candidateStaticSites']
  need(meta['F041']==dict(bed=list(BED),observer=list(OBS),level=7,runtimeActivated=False,aerialApproval=False) and tuple(meta['F040']['bed'])==OTHER,'exact separate authored static footprints')
  sp=cz.read(row['speciesNativePath']);need(h(sp)==row['speciesNativeSha256'],'wrong released Duskull')
  species=json.loads(sp);need(species['primaryType']=='ghost' and species['behaviour']['moving']['fly']['canFly'] and not species['behaviour']['moving']['walk']['canWalk'],'must retain real native fly-only Duskull')
  cell,_,_=geom(az);support=(BED[0],BED[1]-1,BED[2]);need(cell(support)=={'Name':'minecraft:andesite'},'historical substrate missing')
  obsraw=[(p,cell(p))for p in [(OBS[0],OBS[1]-1,OBS[2]),OBS,(OBS[0],OBS[1]+1,OBS[2])]]
  need(obsraw[0][1]=={'Name':'minecraft:andesite'} and all(air(v)for _,v in obsraw[1:]),'unsafe exact dry observer')
  ps=list(map(q,POINTS));eye=q(EYE);body=set();low=set();rays=set()
  for a,b in zip(ps,ps[1:]):
   body|=vox_sweep(a,b,(F(-1,2),F(-1,4),F(-1,2)),(F(1,2),F(1),F(1,2)))
   low|=vox_sweep(a,b,(F(-1,2),F(-1),F(-1,2)),(F(1,2),F(-1,2),F(1,2)))
   ta=(a[0],a[1]+F(2,5),a[2]);tb=(b[0],b[1]+F(2,5),b[2]);rays|=ray_triangle(eye,ta,tb)
  need(len(body)==49 and len(low-body)==20 and all(air(cell(p))for p in body|low|rays),'continuous Duskull volume or ray blocked')
  need(all(p[0]>1768 and hypot(p[0]-OTHER[0],p[2]-OTHER[2])>3 for p in body|low|rays),'Duskull volume aliases Dreepy west seat')
  roof=set()
  # Exact complete projected conservative body columns under real solid roof;
  # no purely sampled shelter claim, no inherited west alcove authority.
  for x,z in sorted({(p[0],p[2]) for p in body}):
   cap=next(((x,y,z)for y in range(137,141)if not air(cell((x,y,z)))),None)
   need(cap is not None and cell(cap)['Name'] in ('minecraft:tuff_bricks','minecraft:stone_bricks','minecraft:polished_tuff'),'missing exact eastern roof column')
   roof.add(cap)
  local=wide(az,1767,-677,100);graph=native_dry_graph(solids(local))
  blocked={p for p in graph if hypot(p[0]-OTHER[0],p[2]-OTHER[2])<=3 or 1772<=p[0]<=1776 and -684<=p[2]<=-680}
  east=(1783,133,-677);south=(1773,133,-665)
  pa=path(graph,OBS,east,blocked);pb=path(graph,OBS,south,blocked|set(pa[1:]));ra=path(graph,east,OBS,blocked|set(pb[1:]));rb=path(graph,south,OBS,blocked|set(pa[1:]))
  need(all((pa,pb,ra,rb)) and not set(pa[1:])&set(pb[1:]),'two separate native dry withdrawals unavailable')
  routecells={(x,y+j,z)for p in [*pa,*pb,*ra,*rb]for x,y,z in [p]for j in (-1,0,1)}
  rawcells=[[list(p),cell(p)]for p in sorted(body|low|rays|roof|routecells|{support})]
  return {'schema':'origins/corrected-duskull-east-weatherhouse-hover-geometry/1','geometry':ARCHIVE,'sourceRotation':ROTATION,'releasedCobblemon':MOD,'nativePopulationApproved':False,'nativeCaptureApproved':False,'nativeHoverContainmentApproved':False,'nativeActive':0,'signedPopulationPolicyChanged':False,'stage33AuthorityRepinned':False,'samePhysicalSeatNoAdditionalConcurrency':True,'row':{'family':'F041','species':'cobblemon:duskull','realm':'Zapdos','level':7,'site':'Thunderhead Weatherhouse east annex','historicalDryBed':BED,'historicalDryBedNotSpawnSeat':True,'dreepyWestBed':OTHER,'stockFly':True,'stockWalk':False,'nativeSpeciesSha256':row['speciesNativeSha256'],'width':.8,'height':.8,'observerFeet':OBS,'observerEye':EYE,'start':POINTS[0],'waypoints':POINTS[1:],'alwaysAirborne':True,'landingAllowed':False,'actualBodyMarginWidth':1,'actualBodyMarginLower':.25,'actualBodyMarginUpper':1,'continuousSweptAirCells':sorted(body),'continuousLowerClearanceCells':sorted(low-body),'continuousRayTriangleCells':sorted(rays),'completeRoofColumns':len(roof),'actualRoofRaw':[[list(p),cell(p)]for p in sorted(roof)],'actualDryWithdrawalRoutes':[pa,pb,ra,rb],'withdrawalEdges':[len(p)-1 for p in (pa,pb,ra,rb)],'allExactRawCells':rawcells,'allExactRawSha256':h(canon(rawcells)),'geometryCandidate':True,'runtimeActivated':False}}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mod',type=Path);p.add_argument('out',type=Path);a=p.parse_args();v=build(a.archive,a.mod);a.out.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n');r=v['row'];print('Duskull actual eastern hover geometry',len(r['continuousSweptAirCells']),len(r['continuousLowerClearanceCells']),len(r['continuousRayTriangleCells']),r['completeRoofColumns'],r['withdrawalEdges'],r['allExactRawSha256'])
