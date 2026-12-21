"""Cinderline abandoned ore-sorting arch: one coherent handmade dry landmark."""
from argparse import ArgumentParser
from pathlib import Path
from collections import deque,Counter
from zipfile import ZipFile
import json
from embercrust_basalt_dike import export,collision,topmap,stance_graph,walk,local_safety,need,D8
from three_realm_mid_hunt_landforms import first_hit,D6
PARENT='c5414de1da6ee1f592832a7eb12ab9644e2281ba3ce154ad669d86e8a363059a'
BOUNDS=(-1910,-1790,1170,1270)
TIE=(-1825,85,1221)
# Front and rear manually authored z spans by height. Abandoned stone
# sorting gate formerly crossed by quarry haul crews. A single broad
# recessed stone arch, not an arbitrary decorative pillar pair.
RING={
 89:((1214,1218),(1225,1229)),
 90:((1215,1219),(1224,1228)),
 91:((1216,1220),(1223,1227)),
 92:((1217,1226),),
 93:((1218,1225),),
}
NORTH_WALL=((-1878,1213,2),(-1877,1213,3),(-1876,1213,4),(-1875,1213,4),(-1874,1213,3),(-1873,1213,3),(-1872,1213,3),(-1871,1213,2),(-1870,1213,1))
SOUTH_WALL=((-1877,1230,1),(-1876,1230,2),(-1875,1230,3),(-1874,1230,3),(-1873,1230,4),(-1872,1230,4),(-1871,1230,2),(-1870,1230,1))
def beds(parent):
 with ZipFile(parent) as z:return json.loads(z.read('geometry-receipt.json'))['composition']['cinderlineFulgarHuntFans']['realms']['moltres']['beds']
def design(old,profiles):
 W=collision(old);T=topmap(W);g0=stance_graph(W);_,d0=walk(W,g0,TIE);add={};tags={}
 protected=set()
 for f in profiles:
  bx,by,bz=f['bed'];protected.update((X,by+j,Z) for X in range(bx-2,bx+3) for Z in range(bz-2,bz+3) for j in range(-1,4))
  for p in [f['observer']]+f['retreatA']+f['retreatB']:
   x,y,z=p;protected.update((x,y+i,z) for i in (-1,0,1,2))
 def put(p,k,tag):
  need(p not in protected,'arch would touch a signed habitat/retreat')
  if p in old:return
  add[p]=k;tags[p]=tag
 # Broad grounded ash-stone abutments and buried base courses.
 for x in range(-1874,-1867):
  for z in list(range(1214,1217))+list(range(1227,1230)):
   h=T[x,z];cap=88 if -1873<=x<=-1869 else h+1
   for y in range(h+1,cap+1):
    k='blackstone' if y<=h+1 else 'polished_tuff' if y in (86,88) else 'tuff_bricks'
    put((x,y,z),k,'grounded arch abutment')
 # Recessed inner ring, dark stone carriage sides and broken rear deck.
 for x in range(-1873,-1868):
  for y,spans in RING.items():
   for lo,hi in spans:
    for z in range(lo,hi+1):
     if x==-1873 and y>=93 and z>=1223:continue
     if x==-1872 and y==93 and z in (1224,1225):continue
     k='polished_tuff' if x in (-1869,-1873) and y>=89 and (z in (1218,1219,1224,1225) or y==92 and 1220<=z<=1223) else 'tuff_bricks' if y in (90,92,93) else 'stone_bricks'
     if y==93 and x in (-1870,-1869):k='blackstone'
     put((x,y,z),k,'hand-raster voussoir and deck')
 # Broken retaining wingwalls tie the old arch physically into both
 # rock banks; stepped ends read as an abandoned infrastructure spur.
 for x,z,h in NORTH_WALL+SOUTH_WALL:
  h0=T[x,z];h=min(h,1,max(0,min(T.get((x+dx,z+dz),h0-3) for dx,dz in D8)+3-h0))
  for y in range(h0+1,h0+h+1):
   k='blackstone' if y==h0+1 else 'tuff_bricks' if y<h0+h else 'polished_tuff'
   put((x,y,z),k,'retaining wingwall')
 # A tiny exposed rust-colored original metal bracket pair, anchored
 # within the masonry side, not a service/resource claim.
 for x,z,y in ((-1868,1215,87),(-1868,1228,87)):
  if (x,y,z) in add:put((x,y,z),'copper_block','embedded ore-gate bracket')
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,o)) in old for o in D6)};seen=set(roots);todo=deque(roots)
 while todo:
  p=todo.popleft()
  for o in D6:
   q=tuple(a+b for a,b in zip(p,o))
   if q in add and q not in seen:seen.add(q);todo.append(q)
 need(roots and seen==add.keys(),'ungrounded structural block')
 C=collision(old|add);g1=stance_graph(C);_,d1=walk(C,g1,TIE)
 # Preserve dry actual old/new bed observation fields, rays and retreats.
 for f in profiles:
  b,o=[tuple(f[k]) for k in ('bed','observer')]
  need((d0[b],d0[o])==(d1[b],d1[o]),'arch changed bed route')
  need(first_hit(old|add,(o[0]+.5,o[1]+1.62,o[2]+.5),(b[0]+.5,b[1]+.4,b[2]+.5)) is None,'arch obstructed bed ray')
  need(all(tuple(p) in d1 for k in ('retreatA','retreatB') for p in f[k]),'arch interrupts retreat')
 # Dry pass through broad opening verified using actual ordinary steps,
 # not teleports or arbitrary camera inside a wall.
 A=(-1866,T[-1866,1221]+1,1221);B=(-1876,T[-1876,1221]+1,1221)
 _,da=walk(W,g0,A);p,db=walk(C,g1,A)
 need(B in db and db[B]==da[B], 'old channel crossing changed')
 need(all(all((x,y+j,z) not in C for j in (0,1)) for x,y,z in [(x,T[x,z]+1,z) for x in range(-1873,-1868) for z in range(1219,1225)]),'opening lacks two-block ordinary headroom')
 check={(x+dx,z+dz) for x,y,z in add for dx,dz in ((0,0),)+D8}
 _,ab,ap=local_safety(W,g0,TIE,check);_,bb,bp=local_safety(C,g1,TIE,check)
 need(not(bb-ab),'arch introduces unsafe drop '+str(list(sorted(bb-ab))[:8]))
 # No reachable upper deck: abandoned top is not an unguarded route.
 need(not any(p[1]>=94 and -1875<=p[0]<=-1867 and 1213<=p[2]<=1231 for p in d1),'unsafe upper deck reachable')
 return add,set(),{'added':len(add),'removed':0,'recolored':0,'rootContacts':len(roots),'authoredFamilies':dict(Counter(tags.values())),'oldReachableStances':len(d0),'newReachableStances':len(d1),'oldLocalSafetyProbes':ap,'newLocalSafetyProbes':bp,'oldUnsupportedEdges':len(ab),'newUnsupportedEdges':len(bb),'addedUnsupportedEdges':len(bb-ab),'channelApproach':A,'channelExit':B,'channelCrossing':db[B],'bedsExact':len(profiles),'opening':{'width':6,'minimumBodyClearance':2,'upperDeckReachable':False}}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','out','codec'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.parent)
 print(json.dumps(export(**vars(a),parent_pin=PARENT,designer=lambda w:design(w,profiles),receipt_key='cinderlineSortingArch',bounds=BOUNDS,readme=b'OFF Cinderline Sorting Arch.\n'),sort_keys=True,indent=2))
