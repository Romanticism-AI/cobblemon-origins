"""Abandoned Fulgar Windwatch: hand-rastered broken storm-dial landmark, OFF."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter,deque
from zipfile import ZipFile
import json
from embercrust_basalt_dike import export,collision,topmap,stance_graph,walk,local_safety,need,D8
from three_realm_mid_hunt_landforms import first_hit,D6
PARENT='02acea13379500fa410723395612c7a6c5821934a539be1f0ff545863c0bc164'
BOUNDS=(2230,2360,205,295);TIE=(2323,97,252)
# Broken 3/4 vertical circular dial in Y/Z, two-layer stone/metal
# frame, exposed calibrated copper pointer. North quadrant survives,
# east upper quadrant is broken. One former instrument, not generic posts.
OUTLINE={
 103:((245,249),),104:((243,245),(249,251)),
 105:((242,244),(250,252)),106:((242,243),(251,252)),
 107:((242,243),(251,252)),108:((242,243),(251,251)),
 109:((242,243),),110:((243,245),),111:((245,247),),
}
# Low asymmetric broken wind-screen around instrument pedestal, steps
# down toward old dry route. Each height capped against actual ground.
SCREEN=((2281,243,2),(2282,243,2),(2283,243,2),(2284,243,1),(2281,244,2),(2281,245,2),(2281,246,1),
        (2281,247,2),(2282,248,1),(2283,249,1))
def beds(p):
 with ZipFile(p) as z:return json.loads(z.read('geometry-receipt.json'))['composition']['cinderlineFulgarHuntFans']['realms']['zapdos']['beds']
def design(old,profiles):
 W=collision(old);T=topmap(W);G=stance_graph(W);_,d0=walk(W,G,TIE);add={};tags={}
 protected=set()
 for f in profiles:
  x,y,z=f['bed'];protected.update((X,y+j,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3) for j in range(-1,4))
  for p in [f['observer']]+f['retreatA']+f['retreatB']:
   x,y,z=p;protected.update((x,y+j,z) for j in (-1,0,1,2))
 def put(p,m,tag):
  need(p not in protected,'windwatch intersects protected native wildlife')
  if p in old:return
  add[p]=m;tags[p]=tag
 # Stepped stone plinth, one weathered exposed support inset in bank.
 for x in range(2283,2289):
  for z in range(244,251):
   H=T[x,z];h=1 if x in (2283,2288) or z in (244,250) else 2
   cap=min(H+h,min(T.get((x+dx,z+dz),H-3) for dx,dz in D8)+3)
   for y in range(H+1,cap+1):put((x,y,z),'blackstone' if y==H+1 else 'polished_andesite','grounded stepped pedestal')
 # Back-splayed carved buttress, central instrument mounting block.
 for x,z,cap in ((2284,246,103),(2284,247,108),(2284,248,105),(2285,246,103),(2285,247,107),(2285,248,103),(2286,247,103)):
  H=T[x,z]
  for y in range(H+1,cap+1):
   k='basalt' if y<=H+2 else 'cobbled_deepslate' if y<103 else 'stone_bricks'
   put((x,y,z),k,'tapered instrument buttress')
 # Actual dial rim is two blocks deep at the back and one on broken
 # front edge. Sparse copper on calibrated surviving inner rim, not
 # a generic column or glowing treasure.
 copper={(103,246),(104,244),(106,242),(108,242),(110,244),(111,246)}
 for x in (2284,2285):
  for y,spans in OUTLINE.items():
   for lo,hi in spans:
    for z in range(lo,hi+1):
     if x==2284 and (y,z) in {(111,245),(110,245),(108,251)}:continue
     put((x,y,z),'copper_block' if x==2285 and (y,z) in copper else 'polished_andesite' if x==2285 else 'cobbled_deepslate','broken calibrated dial rim')
 # Central axle and surviving diagonal needle supported by mounting;
 # all pointer blocks are face-connected, not floating.
 for y,z in ((107,247),(108,247),(108,246),(109,246),(109,245),(110,245)):
  put((2286,y,z),'copper_block' if (y,z)!=(107,247) else 'blackstone','old copper dial needle')
 # Rear axle brace ties visible needle to dark support.
 for x in (2284,2285,2286):put((x,107,247),'blackstone','grounded axle brace')
 for x,z,h in SCREEN:
  H=T[x,z];h=min(h,max(0,min(T.get((x+dx,z+dz),H-3) for dx,dz in D8)+3-H))
  for i in range(1,h+1):put((x,H+i,z),'basalt' if i==1 else 'cobbled_deepslate','broken wind-screen remnant')
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,o)) in old for o in D6)};seen=set(roots);todo=deque(roots)
 while todo:
  p=todo.popleft()
  for o in D6:
   q=tuple(a+b for a,b in zip(p,o))
   if q in add and q not in seen:seen.add(q);todo.append(q)
 need(roots and seen==add.keys(),'ungrounded dial cell '+str(sorted(add.keys()-seen)[:8]))
 C=collision(old|add);g1=stance_graph(C);_,d1=walk(C,g1,TIE)
 for f in profiles:
  b,o=[tuple(f[k]) for k in ('bed','observer')]
  need((d0[b],d0[o])==(d1[b],d1[o]),'windwatch changes bed route')
  need(first_hit(C,(o[0]+.5,o[1]+1.62,o[2]+.5),(b[0]+.5,b[1]+.4,b[2]+.5)) is None,'windwatch obstructs habitat sight')
  need(all(tuple(p) in d1 for k in ('retreatA','retreatB') for p in f[k]),'windwatch blocks retreat')
 A=(2310,T[2310,252]+1,252);B=(2280,T[2280,252]+1,252)
 _,a=walk(W,G,A);_,b=walk(C,g1,A);need(a[B]==b[B],'old dry channel crossing altered')
 check={(x+dx,z+dz) for x,y,z in add for dx,dz in ((0,0),)+D8};_,ab,ap=local_safety(W,G,TIE,check);_,bb,bp=local_safety(C,g1,TIE,check)
 need(not(bb-ab),'windwatch introduces unsafe drop '+str(sorted(bb-ab)[:12]))
 need(not any(p[1]>=103 and 2281<=p[0]<=2289 and 242<=p[2]<=252 for p in d1),'unsafe instrument deck reachable')
 return add,set(),dict(added=len(add),removed=0,recolored=0,rootContacts=len(roots),authoredFamilies=dict(Counter(tags.values())),bedsExact=len(profiles),channelCrossing=b[B],oldLocalSafetyProbes=ap,newLocalSafetyProbes=bp,oldUnsupportedEdges=len(ab),newUnsupportedEdges=len(bb),addedUnsupportedEdges=len(bb-ab),oldReachableStances=len(d0),newReachableStances=len(d1),instrumentUpperReachable=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','out','codec'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.parent)
 print(json.dumps(export(**vars(a),parent_pin=PARENT,designer=lambda w:design(w,profiles),receipt_key='fulgarWindwatchDial',bounds=BOUNDS,readme=b'OFF Fulgar Windwatch Dial.\n'),sort_keys=True,indent=2))
