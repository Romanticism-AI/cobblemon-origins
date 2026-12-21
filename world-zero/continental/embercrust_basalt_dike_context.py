"""Embercrust dike V2: mineral strata, ash trail, rooted charcoal scrub. OFF."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
from math import hypot
import json
from embercrust_basalt_dike import (export,profile,dome,BOX,collision,topmap,stance_graph,walk,local_safety,need,SOLID,D8)
PARENT='613659cac24bfb29fca4ce9f4bb6f4a657c3262ef5c1d9a634e54e83378a2861'
# Rooted deadwood clusters, hand-sited away from central saddle.
# varied silhouettes: lone scorched snag, folded pair, one sheltered survivor.
STEMS=((-533,2158,4,1,-1),(-515,2178,3,-1,1),(-486,2181,5,1,1),(-461,2157,4,-1,-1))
def design(old):
 wc=collision(old);T=topmap(wc);delta={};tags={}
 xa,xb,za,zb=BOX
 def put(p,m,tag):
  if old.get(p)!=m:delta[p]=m;tags[p]=tag
 for x in range(xa,xb):
  for z in range(za,zb):
   if (x,z) not in T:continue
   H=T[x,z];c,n,na,s,sa=profile(x);side=z-c
   # Material-only center strip, irregular worn pale ash tread through the saddle.
   if abs(side)<=4.4:
    if old.get((x,H,z))=='tuff' and 1.75<abs(side)<4.4 and dome(x+480,51)>.15:
     put((x,H,z),'smooth_basalt' if abs(side)>3.0 else 'andesite','worn-ash-verge')
    continue
   north=dome(z-(c-n),10.5)*na*.8
   south=dome(z-(c+s),8.5)*sa
   if max(north,south)<.6:continue
   for Y in range(H-4,H+1):
    p=(x,Y,z);was=old.get(p)
    if was not in SOLID:continue
    if Y<H and all((x+dx,Y,z+dz) in old for dx,dz in D8):continue
    # A black volcanic intrusion visibly crosses lighter old rock.
    # Continuous mineral bands follow first north ridge, central saddle
    # break and main high north crest; not random single-cell color noise.
    if side<0:
     band=(Y-(132+(x+534)*.10))
     if north>=4 and band>=2:
      k='basalt' if int((x+534)/5+band/3)%5<3 else 'blackstone'
      if 3.5<band<5.5:k='smooth_basalt'
     elif north>=2:k='andesite' if band<1.5 else 'smooth_basalt'
     else:k='tuff' if abs(side)>19 else 'andesite'
    else:
     band=Y-(132+(x+534)*.10)
     if 0.4<band<2.0 or south<2.5 and abs(side)<9:k='terracotta'
     elif band>=3 and south>=3:k='basalt' if band>5 else 'blackstone'
     else:k='andesite' if abs(side)>15 else 'tuff'
    put(p,k,'mineral-strata')
 # Scorched woody debris is deliberately sparse (4 irregular silhouettes).
 # Do not put decorative objects on the central road or inherited native content.
 for x,z,h,dx,dz in STEMS:
  H=T[x,z];need(abs(z-profile(x)[0])>=7,'stem on dry saddle')
  need(old.get((x,H,z)) in SOLID,'stem lacks grounded rock')
  for j in range(1,h+1):
   p=(x+(dx if j>=h-1 else 0),H+j,z+(dz if j>=h else 0))
   need(p not in old and p not in delta,'stem would overwrite native');put(p,'spruce_log','scorched-trunk')
  # Trunk bends remain joined by a short cross branch, rooted bottom flares.
  for px,py,pz in ((x,H+h-1,z),(x+dx,H+h-1,z),(x+dx,H+h,z)):
   if (px,py,pz) not in old and (px,py,pz) not in delta:put((px,py,pz),'spruce_log','scorched-branch')
  for qx,qz in ((x-dx,z),(x,z-dz)):
   q=(qx,H+1,qz)
   if q not in old and q not in delta and (qx,H,qz) in old:put(q,'spruce_log','charcoal-root')
  if (x,z)==(-486,2181):
   for q in ((x+dx-1,H+h,z+dz),(x+dx,H+h,z+dz+1),(x+dx,H+h+1,z+dz)):
    if q not in old and q not in delta:put(q,'spruce_leaves','sheltered-green-tip')
 w=old|delta;C=collision(w);g0,g1=stance_graph(wc),stance_graph(C)
 starts=((-541,T[-541,2167]+1,2167),(-430,T[-430,2170]+1,2170),(-500,T[-500,2135]+1,2135),(-500,T[-500,2195]+1,2195))
 crossings=[]
 for st in starts:
  _,a=walk(wc,g0,st);_,b=walk(C,g1,st)
  need(all(a[p]==b[p] for p in starts),'V2 changed local crossing')
  crossings.append({str(p):a[p] for p in starts})
 check={(x+dx,z+dz) for x,y,z in delta for dx,dz in ((0,0),)+D8}
 a,ab,ap=local_safety(wc,g0,starts[0],check);b,bb,bp=local_safety(C,g1,starts[0],check)
 need(not (bb-ab),'context added unsupported drops '+str(list(sorted(bb-ab))[:8]))
 return delta,set(),dict(added=sum(p not in old for p in delta),removed=0,recolored=sum(p in old and old[p]!=m for p,m in delta.items()),localCrossings=crossings,oldUnsupportedEdges=len(ab),newUnsupportedEdges=len(bb),addedUnsupportedEdges=len(bb-ab),newLocalSafetyProbes=bp,oldLocalSafetyProbes=ap,authoredFamilies=dict(Counter(tags.values())),oldReachableStances=len(a),newReachableStances=len(b))
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','out','codec'):p.add_argument(k,type=Path)
 print(json.dumps(export(**vars(p.parse_args()),parent_pin=PARENT,designer=design,receipt_key='embercrustBasaltDikeContext',readme=b'OFF Embercrust Basalt Dike context V2.\n'),sort_keys=True,indent=2))
