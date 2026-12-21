"""Embercrust dike V3 sibling of V2: reject blunt deadwood, model mineral footings."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
import json
from embercrust_basalt_dike import export,collision,topmap,stance_graph,walk,local_safety,need,D8
from embercrust_basalt_dike_context import design as context
PARENT='613659cac24bfb29fca4ce9f4bb6f4a657c3262ef5c1d9a634e54e83378a2861'
# One eroded north foot extending from the rock mass toward the west
# arrival and a lower weathered fragment contiguous with southern shoulder.
# Raster sections explicitly shape asymmetric, ground-rooted volcanic talus.
FOOT={
 2155:[(-537,-531,1),(-530,-526,2)],
 2156:[(-539,-533,1),(-532,-528,2),(-527,-525,3)],
 2157:[(-539,-536,1),(-535,-531,2),(-530,-526,3)],
 2158:[(-538,-535,1),(-534,-531,2),(-530,-527,3)],
 2159:[(-536,-533,1),(-532,-530,2),(-529,-526,2)],
 2160:[(-534,-531,1),(-530,-527,2)],
 2161:[(-532,-529,1)],
 2177:[(-459,-455,1),(-454,-452,2)],
 2178:[(-462,-459,1),(-458,-454,2),(-453,-451,1)],
 2179:[(-463,-460,1),(-459,-455,2),(-454,-451,2)],
 2180:[(-460,-456,1),(-455,-452,2)],
 2181:[(-456,-453,1)],
}
def design(old):
 # Reuse validated mineral hierarchy, expressly discard V2 visually
 # unconvincing free-standing logs; do NOT treat them as part of V3.
 context_delta,_,_=context(old)
 delta={p:v for p,v in context_delta.items() if p in old};tags={p:'inherited-mineral-context' for p in delta}
 W=collision(old);T=topmap(W)
 for z,rows in FOOT.items():
  for lo,hi,height in rows:
   for x in range(lo,hi+1):
    H=T[x,z]
    for i in range(1,height+1):
     p=x,H+i,z;need(p not in old,'talus over older occupied block')
     k='andesite' if i==1 and height<=2 else 'basalt' if i==height else 'blackstone'
     delta[p]=k;tags[p]='rooted-angular-talus'
 # One low volcanic reddish trace beneath the north fracture, irregular
 # patches along a visible foreground seam, not all-over surface recolor.
 for x in range(-545,-521):
  for z in range(2158,2165):
   H=T[x,z]
   if old.get((x,H,z))=='tuff' and abs(z-(2160+.11*(x+545)))<1.45 and (x+545)//5!=2:
    delta[x,H,z]='smooth_basalt' if z<2161 else 'andesite';tags[x,H,z]='weathered-foreground-seam'
 C=collision(old|delta);g0,g1=stance_graph(W),stance_graph(C)
 starts=((-541,T[-541,2167]+1,2167),(-430,T[-430,2170]+1,2170),(-500,T[-500,2135]+1,2135),(-500,T[-500,2195]+1,2195))
 crossings=[]
 for st in starts:
  _,a=walk(W,g0,st);_,b=walk(C,g1,st);need(all(a[p]==b[p] for p in starts),'V3 changed local crossing')
  crossings.append({str(p):a[p] for p in starts})
 check={(x+dx,z+dz) for x,y,z in delta for dx,dz in ((0,0),)+D8}
 a,ab,ap=local_safety(W,g0,starts[0],check);b,bb,bp=local_safety(C,g1,starts[0],check)
 need(not (bb-ab),'V3 adds unsupported drops '+str(list(sorted(bb-ab))[:12]))
 return delta,set(),dict(added=sum(p not in old for p in delta),removed=0,recolored=sum(p in old and old[p]!=m for p,m in delta.items()),localCrossings=crossings,oldUnsupportedEdges=len(ab),newUnsupportedEdges=len(bb),addedUnsupportedEdges=len(bb-ab),newLocalSafetyProbes=bp,oldLocalSafetyProbes=ap,authoredFamilies=dict(Counter(tags.values())),oldReachableStances=len(a),newReachableStances=len(b),rejectedV2Decoration=True)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','out','codec'):p.add_argument(k,type=Path)
 print(json.dumps(export(**vars(p.parse_args()),parent_pin=PARENT,designer=design,receipt_key='embercrustBasaltDikeWeathered',readme=b'OFF Embercrust weathered dike V3 sibling.\n'),sort_keys=True,indent=2))
