"""Exact full-block ray intersection from same native old gate eyes to V3 dry path."""
from argparse import ArgumentParser
from collections import deque
from math import floor
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno')]
from mid_corridor_graded_entrances import BASE,DIR,local,SITES,h,need,FLORA
from verify_graded_corridor_entrances import FULL

def solids(cols):return {(x,y,z) for (x,z),v in cols.items() for y,m in v.items() if m not in FLORA}
def intersect(cells,eye,target):
    # Exact parametric voxel slab intersection (nonzero length only;
    # not sampled pixels, nor a claim about native camera lighting).
    d=[b-a for a,b in zip(eye,target,strict=True)];hits=[]
    bounds=[range(floor(min(a,b)),floor(max(a,b))+1) for a,b in zip(eye,target,strict=True)]
    for x in bounds[0]:
        for y in bounds[1]:
            for z in bounds[2]:
                q=x,y,z
                if q not in cells:continue
                lo,hi=0.,1.
                for a,v,i in zip(eye,d,q,strict=True):
                    if abs(v)<1.e-12:
                        if not i<=a<i+1:lo=1.;hi=0.;break
                    else:
                        A,B=sorted(((i-a)/v,(i+1-a)/v));lo=max(lo,A);hi=min(hi,B)
                if hi-lo>1.e-10:hits.append((lo,q))
    return min(hits)[1] if hits else None

def available(cells,p):
    x,y,z=p;return (x,y-1,z) in cells and (x,y,z) not in cells and (x,y+1,z) not in cells

def reachable(cells,start):
    seen={start:0};queue=deque([start]);need(available(cells,start),'gate eye no native feet')
    while queue:
        x,y,z=queue.popleft()
        if seen[x,y,z]>=55:continue
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            X,Z=x+dx,z+dz
            for dy in (0,1,-1):
                n=X,y+dy,Z
                if n in seen or not available(cells,n):continue
                if dy==1 and (x,y+2,z) in cells or dy==-1 and (X,y+1,Z) in cells:continue
                seen[n]=seen[x,y,z]+1;queue.append(n)
    return seen

def verify(base,candidate):
    need((h(base.read_bytes()),h(candidate.read_bytes()))==(BASE,FULL),'wrong native V2/V3 input')
    report={}
    with ZipFile(base) as a,ZipFile(candidate) as b:
        for r,cfg in SITES.items():
            x,fy,z=cfg['eye'];box=(x-48,x+48,z-32,z+32);before,after=[solids(local(arc,box)) for arc in (a,b)];eye=x+.5,fy+1.62,z+.5;d=reachable(after,cfg['eye']);rows=[]
            for depth in range(6,31):
                for lateral in range(-4,5):
                    X=x+DIR[r]*depth;Z=z+lateral
                    for Y in range(fy-12,fy+20):
                        if (X,Y,Z) not in d:continue
                        aim=X+.5,Y+1.62,Z+.5
                        old=intersect(before,eye,aim);new=intersect(after,eye,aim)
                        rows.append({'forwardBlocks':depth,'sideBlocks':lateral,'targetFeet':[X,Y,Z],'actualDrySteps':d[X,Y,Z],'beforeFirstHit':old,'afterFirstHit':new})
            improved=[v for v in rows if v['beforeFirstHit'] is not None and v['afterFirstHit'] is None]
            clearBefore=[v for v in rows if v['beforeFirstHit'] is None];clearAfter=[v for v in rows if v['afterFirstHit'] is None]
            need(improved,'no actual new visible approach from old gate '+r)
            report[r]={'oldEye':eye,'nativeReachableTargetsTested':len(rows),'clearRaysV2':len(clearBefore),'clearRaysV3':len(clearAfter),'newlyClearRays':len(improved),'furthestNewlyClearTarget':max(improved,key=lambda v:(v['forwardBlocks'],-abs(v['sideBlocks'])))}
    return {'base':BASE,'candidate':FULL,'reference':'Full native collision voxel slab rays to actual dry reachable V3 target eyes. Stock client rendering not claimed.','realms':report,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
