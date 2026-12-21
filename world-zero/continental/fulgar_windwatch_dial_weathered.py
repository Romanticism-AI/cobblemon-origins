"""Windwatch V2: recognizable broken circular dial, aged stone rim and short needle."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
import json
from embercrust_basalt_dike import export,collision,topmap,stance_graph,walk,local_safety,need,D8
from fulgar_windwatch_dial import BOUNDS,TIE,beds
from three_realm_mid_hunt_landforms import first_hit
PARENT='d74cc9b7a4d3c887e4f405fd212c48881b62ce4e683fb1dcc8ea68a105df01b9'
# Recover visible circular rim continuity but leave one deliberate
# missing upper-right arc segment. The needle terminates inside the
# circle and does not touch its upper frame.
RESTORE={ (x,y,z) for x in (2284,2285) for y,z in ((108,252),(109,251),(109,252),(110,249),(110,250),(110,251),(111,248)) }
NEEDLE_CUT={(2286,110,245),(2286,109,245)}
MARKERS={(103,247),(107,242),(107,252),(111,246)}
def design(old,profiles):
 W=collision(old);T=topmap(W);G=stance_graph(W);_,d0=walk(W,G,TIE);delta={};tags={}
 need(NEEDLE_CUT<=old.keys(),'native pointer cut mismatch')
 for p in RESTORE:
  if p not in old:delta[p]='cobbled_deepslate';tags[p]='recovered circular outline'
 for x in (2284,2285):
  for y in range(103,112):
   for z in range(242,253):
    p=x,y,z;v=old.get(p)
    if v not in ('copper_block','polished_andesite','cobbled_deepslate'):continue
    # Body uses aged rough dark stone and a narrow gray cut face.
    # Copper limited to three/four calibration ticks, not giant orange crown.
    if (y,z) in MARKERS and x==2285:k='copper_block'
    elif x==2284 or z in (242,252) or y in (103,111):k='cobbled_deepslate'
    else:k='andesite'
    if v!=k:delta[p]=k;tags[p]='aged dial rim and restrained calibration'
 # Remove the copper cap appearance: surviving pointer is exactly
 # three short inward-facing segments, and axle remains dark.
 for y,z in ((107,247),(108,247),(108,246),(109,246)):
  p=2286,y,z
  if p in old and p not in NEEDLE_CUT:delta[p]='blackstone' if y==107 else 'copper_block';tags[p]='short internal pointer'
 protected=set()
 for f in profiles:
  x,y,z=f['bed'];protected.update((X,y+j,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3) for j in range(-1,4))
  for p in [f['observer']]+f['retreatA']+f['retreatB']:
   x,y,z=p;protected.update((x,y+j,z) for j in (-1,0,1,2))
 need(not (NEEDLE_CUT|delta.keys())&protected,'dial V2 wildlife raw guard drift')
 C=collision({p:m for p,m in old.items() if p not in NEEDLE_CUT}|delta);g1=stance_graph(C);_,d1=walk(C,g1,TIE)
 for f in profiles:
  b,o=[tuple(f[k]) for k in ('bed','observer')];need((d0[b],d0[o])==(d1[b],d1[o]),'dial V2 distance drift')
  need(first_hit(C,(o[0]+.5,o[1]+1.62,o[2]+.5),(b[0]+.5,b[1]+.4,b[2]+.5)) is None,'dial V2 ray obstruction')
  need(all(tuple(p) in d1 for k in ('retreatA','retreatB') for p in f[k]),'dial V2 retreat drift')
 A=(2310,96,252);B=(2280,96,252);_,a=walk(W,G,A);_,b=walk(C,g1,A);need(a[B]==b[B]==30,'dial V2 channel drift')
 check={(x+dx,z+dz) for x,y,z in NEEDLE_CUT|delta.keys() for dx,dz in ((0,0),)+D8};_,ab,ap=local_safety(W,G,TIE,check);_,bb,bp=local_safety(C,g1,TIE,check)
 need(not(bb-ab),'dial V2 adds unsafe drop')
 need(not any(p[1]>=103 and 2281<=p[0]<=2289 and 242<=p[2]<=252 for p in d1),'unsafe upper instrument accessible')
 return delta,NEEDLE_CUT,dict(added=sum(p not in old for p in delta),removed=len(NEEDLE_CUT),recolored=sum(p in old and old[p]!=v for p,v in delta.items()),authoredFamilies=dict(Counter(tags.values())),bedsExact=len(profiles),channelCrossing=30,oldReachableStances=len(d0),newReachableStances=len(d1),oldLocalSafetyProbes=ap,newLocalSafetyProbes=bp,oldUnsupportedEdges=len(ab),newUnsupportedEdges=len(bb),addedUnsupportedEdges=len(bb-ab),upperInstrumentReachable=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','out','codec'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.parent)
 print(json.dumps(export(**vars(a),parent_pin=PARENT,designer=lambda w:design(w,profiles),receipt_key='fulgarWindwatchDialWeathered',bounds=BOUNDS,readme=b'OFF weathered Fulgar Windwatch Dial V2.\n'),sort_keys=True,indent=2))
