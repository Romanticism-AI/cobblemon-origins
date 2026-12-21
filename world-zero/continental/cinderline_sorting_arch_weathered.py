"""Cinderline weathered arch V2, hand-selected fractured masonry and rubble."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
import json
from embercrust_basalt_dike import export,collision,topmap,stance_graph,walk,local_safety,need,D8
from cinderline_sorting_arch import BOUNDS,TIE,beds
from three_realm_mid_hunt_landforms import first_hit
PARENT='fb52b37d5b21b121152659f6c3cf43ba709c641b93fd59542c7dbb0523245c61'
# Broken cap at front left and rear/right upper edges; preserve inner
# voussoir ring and every dry opening support, no scattered free blocks.
CUT={(-1869,93,z) for z in (1218,1219,1224,1225)}|{(-1870,93,z) for z in (1218,1225)}|{(-1871,93,1225),(-1873,93,1218),(-1869,92,1217),(-1873,92,1226)}
# Six intentionally localized erosion patches: rain-cut edges, soot
# footings, exposed gray rough-stone surfaces under surviving cut ring.
PATCHES={
 (-1869,86,1214):'basalt',(-1869,87,1214):'tuff',(-1869,88,1214):'andesite',
 (-1869,87,1215):'tuff',(-1869,88,1215):'andesite',(-1869,89,1214):'andesite',
 (-1869,89,1215):'tuff',(-1869,90,1215):'andesite',(-1869,90,1216):'tuff',
 (-1869,91,1216):'andesite',(-1869,91,1217):'tuff',
 (-1869,92,1218):'tuff',(-1869,92,1219):'andesite',
 (-1869,92,1224):'tuff',(-1869,92,1225):'andesite',(-1869,92,1226):'andesite',
 (-1869,91,1226):'andesite',(-1869,90,1227):'tuff',(-1869,89,1228):'andesite',
 (-1869,88,1229):'basalt',(-1869,87,1229):'tuff',(-1869,86,1229):'andesite',
 (-1873,89,1229):'andesite',(-1873,89,1228):'tuff',(-1873,90,1228):'andesite',
 (-1873,91,1227):'tuff',(-1873,92,1224):'andesite',(-1873,92,1225):'tuff',
 (-1873,87,1214):'andesite',(-1873,88,1214):'tuff',(-1873,89,1214):'andesite',
}
RUBBLE=((-1867,1214,1,'blackstone'),(-1867,1215,1,'tuff'),(-1867,1216,1,'andesite'),
        (-1875,1229,1,'tuff'),(-1875,1230,1,'andesite'),(-1876,1230,1,'blackstone'))
def design(old,profiles):
 W=collision(old);T=topmap(W);g0=stance_graph(W);_,d0=walk(W,g0,TIE);delta={};tags={}
 need(CUT<=old.keys(),'fracture requires actual masonry')
 for p,m in PATCHES.items():
  need(p in old,'weathered face absent '+str(p))
  if old[p]!=m:delta[p]=m;tags[p]='weathered fracture material'
 # Unequal one-sided broken sorting wall runs up the north bank,
 # grounded on the ancient fan; it has a single decaying height rhythm.
 for x,z,h in ((-1868,1213,2),(-1867,1213,2),(-1866,1213,2),(-1865,1213,1),(-1864,1213,2),(-1863,1213,1),(-1862,1213,1),(-1861,1214,1)):
  H=T[x,z];h=min(h,max(0,min(T.get((x+dx,z+dz),H-3) for dx,dz in D8)+3-H))
  for j in range(1,h+1):
   p=x,H+j,z
   if p not in old:delta[p]='blackstone' if j==1 else 'tuff_bricks';tags[p]='one-sided sorting-wall remnant'
 # Visible ash/grit at actual channel foot, concentrated beside the
 # abutments and tapering into the unchanged dry fan rather than orange stripe.
 for x in range(-1877,-1863):
  for z in range(1216,1228):
   H=T[x,z];p=(x,H,z)
   if old[p] not in ('terracotta','tuff','andesite','smooth_basalt'): continue
   d=min(abs(z-1217),abs(z-1226))
   if (x+1877)*.20+(d/2.5)**2<3.7 and d<=3:
    q='blackstone' if d==0 else 'smooth_basalt' if d<2 else 'andesite'
    if old[p]!=q:delta[p]=q;tags[p]='irregular ancient ash accumulation'
 # Broader foundation bands are darker than surviving upper cut stone.
 for x in (-1869,-1873):
  for z in (1214,1215,1216,1227,1228,1229):
   for y in (85,86):
    p=(x,y,z)
    if p in old and old[p] in ('tuff_bricks','polished_tuff','stone_bricks'):
     delta[p]='basalt';tags[p]='exposed dark foundation band'
 for x,z,h,m in RUBBLE:
  H=T[x,z];p=x,H+1,z
  if p not in old:delta[p]=m;tags[p]='grounded collapsed fragment'
 protected=set()
 for f in profiles:
  x,y,z=f['bed'];protected.update((X,y+j,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3) for j in range(-1,4))
  for p in [f['observer']]+f['retreatA']+f['retreatB']:
   x,y,z=p;protected.update((x,y+j,z) for j in (-1,0,1,2))
 need(not (CUT|delta.keys())&protected,'weathering intersects protected habitat raw cells')
 C=collision({p:m for p,m in old.items() if p not in CUT}|delta);g1=stance_graph(C);_,d1=walk(C,g1,TIE)
 for f in profiles:
  b,o=[tuple(f[k]) for k in ('bed','observer')]
  need((d0[b],d0[o])==(d1[b],d1[o]),'weathering changes bed distance')
  need(first_hit(C,(o[0]+.5,o[1]+1.62,o[2]+.5),(b[0]+.5,b[1]+.4,b[2]+.5)) is None,'weathering obstructs bed ray')
  need(all(tuple(p) in d1 for k in ('retreatA','retreatB') for p in f[k]),'weathering changed retreats')
 A=(-1866,83,1221);B=(-1876,84,1221);_,a=walk(W,g0,A);_,b=walk(C,g1,A);need(a[B]==b[B]==10,'dry channel changed')
 check={(x+dx,z+dz) for x,y,z in CUT|delta.keys() for dx,dz in ((0,0),)+D8};_,ab,ap=local_safety(W,g0,TIE,check);_,bb,bp=local_safety(C,g1,TIE,check)
 need(not(bb-ab),'weathered arch creates unsafe edge')
 need(not any(p[1]>=94 and -1875<=p[0]<=-1867 and 1213<=p[2]<=1231 for p in d1),'unsafe upper deck reachable')
 return delta,CUT,dict(added=sum(p not in old for p in delta),removed=len(CUT),recolored=sum(p in old and old[p]!=v for p,v in delta.items()),authoredFamilies=dict(Counter(tags.values())),bedsExact=len(profiles),channelCrossing=10,newLocalSafetyProbes=bp,oldLocalSafetyProbes=ap,oldUnsupportedEdges=len(ab),newUnsupportedEdges=len(bb),addedUnsupportedEdges=len(bb-ab),oldReachableStances=len(d0),newReachableStances=len(d1),upperDeckReachable=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','out','codec'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.parent)
 print(json.dumps(export(**vars(a),parent_pin=PARENT,designer=lambda w:design(w,profiles),receipt_key='cinderlineSortingArchWeathered',bounds=BOUNDS,readme=b'OFF weathered Cinderline Sorting Arch V2.\n'),sort_keys=True,indent=2))
