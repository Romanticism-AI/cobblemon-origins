"""Independent native floor mobility and boundary census of exact relief successor."""
from argparse import ArgumentParser
from collections import defaultdict, deque
from pathlib import Path
from zipfile import ZipFile
import json
import numpy as np
from verify_stormcatch_native_boundary import (BASE,D4,D8,FLORA,GATE_SAFETY,plan,
                                               guard_data,h,need,region,records,raw_states)
from stormcatch_relief_gullies import V3,C,R,sculpt,wide
V4='8730bb8765c1ad7eb9960a88254cac2945db1331154367e4098af393f698b5fa'
V5='9eb0f87a281a54a290f62f867d1950fe95351023044865061705462671ea758d'
AIR=FLORA|{'minecraft:air'}

V6='4ac05523217dd39d6334a84ae5078ed21ee83f53d8d5116727ab75548b09b63b'
def audit(before,parent,after,surface,guards,topo):
    scope=h(after.read_bytes());need((h(before.read_bytes()),h(parent.read_bytes()))==(BASE,V3) and scope in (V4,V5,V6),'wrong exact original, parent or relief')
    H,T,O,ramp,X,Z,extra,trees,planned=plan(before,surface,guard_data(guards,topo))
    effective=T.copy()
    for x,y,z in GATE_SAFETY:
        if H[z-Z,x-X]:effective[z-Z,x-X]=y
    with ZipFile(parent)as p:
        r=wide(p,*C,R);m=json.loads(p.read('geometry-receipt.json'))['composition']['stormcatchBasin']
    _,delta,_,_,_=sculpt(r,m,H,T,X,Z)
    for (x,z),v in delta.items():effective[z-Z,x-X]+=v
    jobs=defaultdict(set);boundary=set()
    for j,i in np.argwhere(H):
        x,z=int(i+X),int(j+Z);jobs[region(x//16,z//16)].add(x//16%32+32*(z//16%32))
        for a,b in D8:
            if not H[j+b,i+a]and O[j+b,i+a]!=-999:boundary.add((x+a,z+b))
    for x,z in boundary:jobs[region(x//16,z//16)].add(x//16%32+32*(z//16%32))
    admitted=np.zeros(H.shape,bool);above=np.zeros(H.shape,bool)
    border={};ground=historical=0
    with ZipFile(after)as c,ZipFile(before)as b:
        rr_local={k:v for k,v in wide(c,*C,R).items()if v['Name']not in AIR|{'minecraft:water'}}
        for n,indices in sorted(jobs.items()):
            rr=records(c.read(n));old=records(b.read(n));rx,rz=map(int,n[9:-4].split('.'))
            for idx in sorted(indices):
                cx,cz=rx*32+idx%32,rz*32+idx//32
                a=raw_states(rr[idx]);prior=raw_states(old[idx])if idx in old else {}
                need(all(a.get(k)==v for k,v in prior.items()),'actual historic state changed')
                historical+=len(prior)
                cols=defaultdict(dict)
                for(x,y,z),s in a.items():cols[cx*16+x,cz*16+z][y]=s['Name']
                for(x,z),ys in cols.items():
                    i,j=x-X,z-Z
                    if not(0<=i<H.shape[1]and 0<=j<H.shape[0]):continue
                    if H[j,i]:
                        lo=int(T[j,i])-19;Y=int(effective[j,i])
                        need(all(ys.get(q,'minecraft:air')not in AIR|{'minecraft:water'}for q in range(lo,Y+1))and not any(q<lo for q in ys),'noncontiguous exact native floor')
                        ground+=Y-lo+1
                        admitted[j,i]=all(ys.get(q,'minecraft:air')in AIR for q in (Y+1,Y+2))
                        above[j,i]=ys.get(Y+3,'minecraft:air')in AIR
                        if any((x+a,z+b)in boundary for a,b in D8):border[x,z]=ys
                    elif(x,z)in boundary:border[x,z]=ys
    # Every floor stance has real ground and two-air envelope. Movement
    # edges include the exact top-of-step overhead voxel on lower side.
    def stances(ys):
        solid={q:v for q,v in ys.items()if v not in AIR}
        return {q+1 for q,v in solid.items()if v!='minecraft:water'and q+1 not in solid and q+2 not in solid}
    edges=set();diagonal=set()
    for (x,z),ys in border.items():
        if (x,z)in boundary:continue
        for a,b in D8:
            if (x+a,z+b)not in boundary:continue
            for y in stances(ys):
                for q in stances(border[x+a,z+b]):
                    if abs(q-y)<=1:(edges if(a,b)in D4 else diagonal).add(((x,y,z),(x+a,q,z+b)))
    need(edges=={tuple(map(tuple,v))for v in planned},'actual full perimeter D4 connection differs')
    need(len(diagonal)==19 and all(293<=p[2]<=309 and 293<=q[2]<=309 for p,q in diagonal),'actual full perimeter diagonal connection differs')
    seeds={(p[0]-X,p[2]-Z)for p,q in edges if admitted[p[2]-Z,p[0]-X]}
    seen=set(seeds);queue=deque(seeds)
    while queue:
        i,j=queue.popleft();Y=int(effective[j,i])
        for a,b in D4:
            ii,jj=i+a,j+b;Q=int(effective[jj,ii])
            if (ii,jj)in seen or not admitted[jj,ii] or abs(Q-Y)>1:continue
            if (Q==Y+1 and not above[j,i])or(Q==Y-1 and not above[jj,ii]):continue
            seen.add((ii,jj));queue.append((ii,jj))
    # For D8 floor falls, a high solid column can be a wall rather than
    # an exposed gap. The local full-voxel D8 proof covers new rock/tree
    # occupancy, while this independent whole-floor check conservatively
    # uses the underlying floor when a neighboring column is lower.
    probes=0;unsafe=[]
    for i,j in seen:
        Y=int(effective[j,i])
        for a,b in D8:
            ii,jj=i+a,j+b;probes+=1
            if H[jj,ii]:
                if int(effective[jj,ii])<Y-3:
                    # exact local geometry may block at feet or head
                    if not any((ii+X,q,jj+Z)in rr_local for q in (Y+1,Y+2)) and not any((ii+X,q,jj+Z)in rr_local for q in range(Y-3,Y+1)):
                        unsafe.append((i+X,Y,j+Z,a,b))
            elif not any(v not in AIR|{'minecraft:water'}and Y-3<=q<=Y+2 for q,v in border[ii+X,jj+Z].items()):unsafe.append((i+X,Y,j+Z,a,b))
    need(len(unsafe)==(714 if scope==V4 else 0),'exact strict perimeter gap census differs: '+str(unsafe[:10]))
    return {'schema':'origins/stormcatch-strict-perimeter-diagnostic/1','archive':scope,'actualNativeInteriorColumnCount':int(H.sum()),'actualNativeContiguousFloorBlocks':ground,'actualHistoricalRawStatesCompared':historical,'actualNativeFloorStances':int(admitted.sum()),'actualNativeFloorConnectedStances':len(seen),'actualNativeFloorDisconnectedStances':int(admitted.sum())-len(seen),'actualD8SupportChecks':probes,'actualUnsupportedD8Falls':len(unsafe),'actualUnsafeD8':sorted(unsafe),'supersedesTopOnlyPerimeterSafety':True,'actualD4BoundaryContacts':len(edges),'actualDiagonalBoundaryContacts':len(diagonal),'nativeActivation':False,'visualApproval':False}

if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','parent','after','surface','guards','topo'):p.add_argument(k,type=Path)
    a=vars(p.parse_args())
    print(json.dumps(audit(**a),sort_keys=True,indent=2))
