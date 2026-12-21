"""Sorting Arch V3: old rough basalt infill, clear cut-stone ring, ash channel."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
import json
from embercrust_basalt_dike import export,collision,topmap,stance_graph,walk,local_safety,need,D8
from cinderline_sorting_arch import BOUNDS,TIE,beds
from three_realm_mid_hunt_landforms import first_hit
PARENT='aef4e56268c8f4f69efea344d9f6562f51b7ef74510653d90a05e51145749bdf'
# Hand-selected irregular ash bars along old orange channel, following
# the actual dry meander and leaving intermittent red clay exposed.
BARS=((-1865,1220,5,2),(-1858,1221,4,2),(-1850,1220,5,2),(-1840,1221,4,2),(-1833,1220,3,1))
def design(old,profiles):
 W=collision(old);T=topmap(W);G=stance_graph(W);_,d=walk(W,G,TIE)
 delta={};tags={}
 # Preserve structural silhouette exactly. Make the inner voussoir
 # ring legible as cut gray stone frames in rough basalt/deepslate
 # core rather than modern blue-green repeating tile.
 for x in range(-1873,-1868):
  for y in range(85,94):
   for z in range(1214,1230):
    p=x,y,z;was=old.get(p)
    if was not in ('polished_tuff','tuff_bricks','stone_bricks','andesite','tuff','blackstone'):continue
    if y<89 and z not in (1214,1215,1216,1227,1228,1229):continue
    if y>=89 and (z<1214 or z>1229):continue
    # Inner arch facets receive the cut-stone band, outer mass is rough
    # dark native rock. Weathered fracture shoulders and foundation remain.
    inner= ((y==89 and z in (1218,1225)) or (y==90 and z in (1219,1224)) or (y==91 and z in (1220,1223)) or (y==92 and 1220<=z<=1223))
    if y<=86 and z in (1214,1215,1216,1227,1228,1229):
     k='blackstone' if y==85 else 'basalt'
    elif inner:k='stone_bricks' if x in (-1869,-1873) else 'andesite'
    elif y==93:k='cobbled_deepslate'
    elif y>=89:k='cobbled_deepslate' if (z<1217 or z>1226 or y>=92) else 'andesite'
    elif z in (1216,1227):k='stone_bricks'
    elif z in (1214,1229):k='cobbled_deepslate'
    else:k='andesite' if y>=87 else 'basalt'
    if was!=k:delta[p]=k;tags[p]='rough masonry and cut-stone voussoir'
 # Old one-sided remnants use same material family, no new structure.
 for x in range(-1868,-1860):
  for z in (1213,1214):
   H=T[x,z];p=x,H,z
   if old.get(p)=='tuff_bricks':delta[p]='cobbled_deepslate';tags[p]='rough sorting-wall stone'
 for x,z,rx,rz in BARS:
  for dx in range(-rx,rx+1):
   for dz in range(-rz,rz+1):
    a,b=x+dx,z+dz
    if (a,b) not in T or (dx/rx)**2+(dz/rz)**2>1:continue
    H=T[a,b];p=(a,H,b)
    if old.get(p) not in ('terracotta','smooth_basalt','tuff'):continue
    k='andesite' if dz==0 else 'smooth_basalt' if dx>0 else 'tuff'
    if old[p]!=k:delta[p]=k;tags[p]='worn ash bar in original dry channel'
 protected=set()
 for f in profiles:
  x,y,z=f['bed'];protected.update((X,y+j,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3) for j in range(-1,4))
  for p in [f['observer']]+f['retreatA']+f['retreatB']:
   x,y,z=p;protected.update((x,y+j,z) for j in (-1,0,1,2))
 need(not delta.keys()&protected,'V3 material would change protected native bed/retreat')
 C=collision(old|delta);need(stance_graph(C)==G,'V3 changed native stance field')
 for f in profiles:
  b,o=[tuple(f[k]) for k in ('bed','observer')];need(b in d and o in d,'old habitat witness missing')
  need(first_hit(C,(o[0]+.5,o[1]+1.62,o[2]+.5),(b[0]+.5,b[1]+.4,b[2]+.5)) is None,'V3 habitat ray obstructed')
  need(all(tuple(p) in d for k in ('retreatA','retreatB') for p in f[k]),'V3 habitat retreat changed')
 _,ds=walk(C,G,(-1866,83,1221));need(ds[(-1876,84,1221)]==10,'old channel crossing mismatch')
 return delta,set(),dict(added=0,removed=0,recolored=len(delta),authoredFamilies=dict(Counter(tags.values())),bedsExact=len(profiles),channelCrossing=10,oldReachableStances=len(d),newReachableStances=len(d),oldStanceFieldExact=True)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','out','codec'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.parent)
 print(json.dumps(export(**vars(a),parent_pin=PARENT,designer=lambda w:design(w,profiles),receipt_key='cinderlineSortingArchMasonry',bounds=BOUNDS,readme=b'OFF Cinderline Sorting Arch V3 masonry.\n'),sort_keys=True,indent=2))
