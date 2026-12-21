"""Three additional Articuno L6–9 grounded candidate slots on actual late terrain."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from math import hypot,dist
import json
from three_realm_late_hunt_terraces import export,collision,topmap,stance_graph,walk,reconstruct,first_hit,need
from three_realm_mid_hunt_landforms import D8
from two_realm_mid_hunt_capacity import inherited_witnesses
PARENT='97956364de151b92baf91f6f20320037b8b2b6fa3756aa96215650f7de36a318'
GROUPS={
 'Iceglass Outer Meltwater Shelf':('Articuno',(-1450,123,-1902),210,(
  ('iceglass-bergmite-2','F008','Bergmite',6,(-1596,128,-1884),(-1588,128,-1884),'packed_ice','ice'),)),
 'Needlewind Quiet Snow Shelf':('Articuno',(-1458,136,-1985),170,(
  ('needlewind-sneasel-2','F022','Sneasel',7,(-1466,135,-1982),(-1458,137,-1982),'snow_block','snow'),)),
 'Whiteout Calcite Fold':('Articuno',(-1480,151,-2299),185,(
  ('whiteout-snorunt-2','F024','Snorunt',9,(-1384,149,-2384),(-1392,150,-2384),'snow_block','snow'),)),
}
ALLOWED={'stone','andesite','tuff','polished_tuff','calcite','packed_ice','snow_block','basalt','blackstone'}
def witnesses(p):
 with ZipFile(p) as z:r=json.loads(z.read('geometry-receipt.json'))
 b,f=inherited_witnesses(r)
 b.update({(-1295,105,-447),(-1870,116,-1826),(-1642,93,-573),(-1237,106,-448),(-1357,111,-384),(-1675,102,-1635),(-1480,151,-2299)})
 f.update({(-1294,105,-455),(-1864,116,-1828),(-1641,92,-583),(-1243,105,-448),(-1352,110,-384),(-1669,100,-1624),(-1475,152,-2303)})
 return b,f
def safe(W,p):
 x,y,z=p
 return all(any((x+dx,y+i,z+dz) in W for i in (0,1)) or any((x+dx,h-1,z+dz) in W for h in range(y-3,y+1)) for dx,dz in D8)
def design(realm,anchor,R,rows,w,reg,priorbeds,priorfeet):
 W=collision(w);G=stance_graph(W);_,d=walk(W,G,anchor);T=topmap(W);delta={};out=[]
 for slot,family,species,level,bed,obs,material,style in rows:
  x,y,z=bed;need(reg[family]['species']==species and realm in reg[family]['realms'],'registry mismatch')
  need(bed in d and obs in d and all(hypot(x-a,z-c)>=32 for a,b,c in priorbeds),'unsafe overlap or missing stance')
  floor={(X,y-1,Z) for X in range(x-1,x+2) for Z in range(z-1,z+2)}
  need(all(w.get(p) in ALLOWED and all((p[0],p[1]+j,p[2]) not in w for j in range(1,5)) for p in floor),'actual bed support/air absent')
  need(all(safe(W,(p[0],y,p[2])) for p in floor) and safe(W,obs),'old exposed bed/observer unsafe')
  eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);tar=(x+.5,y+.4,z+.5);need(first_hit(w,eye,tar) is None,'old actual sight ray obstructed')
  # Restrained old exposed ice/snow pocket, no synthetic new acreage.
  for X in range(x-7,x+8):
   for Z in range(z-7,z+8):
    if (X,Z) not in T or ((X-x)/7)**2+((Z-z)/6)**2>1:continue
    H=T[X,Z];p=(X,H,Z);was=w.get(p)
    if was not in ALLOWED or any(hypot(X-a,Z-c)<=2 for a,b,c in priorfeet):continue
    k=material if p in floor else ('packed_ice' if abs(Z-z+.14*(X-x)**2)<2 and style=='ice' else 'snow_block' if H>=y-3 else 'andesite')
    if was!=k:delta[p]=k
  for p in floor:
   need(not any(hypot(p[0]-a,p[2]-c)<=2 for a,b,c in priorfeet),'bed overlaps earlier retreat')
   if w[p]!=material:delta[p]=material
  # Strictly reject any legacy unsupported edge on both chosen 12+
  # dry retreats, not merely an unchanged old cliff hazard.
  excluded={p for p in d if hypot(p[0]-x,p[2]-z)<43 and not safe(W,p)}|priorfeet|{(p[0],y,p[2]) for p in floor}
  excluded.discard(obs);routes=[];vx,vz=obs[2]-z,x-obs[0]
  for sign in (-1,1):
   pp,dd=walk(W,G,obs,exclude=excluded|{p for route in routes for p in route[1:]})
   ends=[p for p,v in dd.items() if 12<=v<=34 and ((p[0]-obs[0])*vx+(p[2]-obs[2])*vz)*sign>=16 and hypot(p[0]-x,p[2]-z)>=13 and hypot(p[0]-x,p[2]-z)<40]
   need(bool(ends),'safe independent retreat missing '+slot);end=min(ends,key=lambda p:(dd[p],p));routes.append(reconstruct(pp,end))
  need(set(routes[0][1:]).isdisjoint(routes[1][1:]) and all(safe(W,p) for path in routes for p in path),'retreat alias or unsafe')
  out.append(dict(slot=slot,family=family,species=species,level=level,bed=bed,observer=obs,bedSupport=material,bedRadius=1,bedClearance=4,anchorToBed=d[bed],anchorToObserver=d[obs],retreatA=routes[0],retreatB=routes[1],rayDistance=round(dist(eye,tar),3),recolored=len(delta),allRetreatAndBedEdgesSafe=True))
 need(stance_graph(collision(w|delta))==G,'late Articuno changes native stance field')
 return delta,out
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','catalog','out','codec'):p.add_argument(k,type=Path)
 a=p.parse_args();b,f=witnesses(a.parent)
 print(json.dumps(export(**vars(a),groups=GROUPS,designer=lambda *v:design(*v,b,f),parent_pin=PARENT,receipt_key='articunoLateHuntCapacity',readme=b'OFF Articuno three late hunt capacity slots.\n'),sort_keys=True,indent=2))
