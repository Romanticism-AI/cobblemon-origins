"""Independent exact actual native boundary, interior floor mobility and root audit."""
from argparse import ArgumentParser
from collections import defaultdict,deque
from pathlib import Path
from zipfile import ZipFile
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from stormcatch_basin import plan,terrain,D4,BASE,CENTER,R,START
from macro_native_landmass_build import h,need,region,records,raw_states
from main_route_rock_relief import guard_data
NEW='e1d04ca50b9304aba5e82cff28a41e01e821a30969e49f7f3ddb3bb31bfe3501'
V2='774e98c31532b3ce0c2aaf3e5126b3a758844183069ba0e78e38d2383d514c1e'
from stormcatch_gate_safety import EDITS as GATE_SAFETY
FLORA={'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}
D8=tuple((i,j)for i in(-1,0,1)for j in(-1,0,1)if i or j)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def audit(before,after,surface,guards,topo):
    scope=h(after.read_bytes());need(h(before.read_bytes())==BASE and scope in (NEW,V2),'wrong exact basin archives')
    g=guard_data(guards,topo);H,T,O,ramp,X,Z,extra,trees,planned=plan(before,surface,g)
    effective=T.copy()
    if scope==V2:
        for p,s in GATE_SAFETY.items():
            extra[p]=s['Name'];x,y,z=p
            if H[z-Z,x-X]:effective[z-Z,x-X]=y
    cols={}
    # Decode actual changed packet native states one time; retain compact
    # column maps only where needed for complete new floor and old boundary.
    jobs=defaultdict(set)
    ij=np.argwhere(H)
    boundary=set()
    for j,i in ij:
        x,z=int(i+X),int(j+Z);jobs[region(x//16,z//16)].add(x//16%32+32*(z//16%32))
        for a,b in D8:
            if not H[j+b,i+a]and O[j+b,i+a]!=-999:boundary.add((x+a,z+b))
    for x,z in boundary:jobs[region(x//16,z//16)].add(x//16%32+32*(z//16%32))
    occupied=np.zeros(H.shape,bool);actualExtra=set();nativeFloor=0;sourceOld=0;rawContactColumns=set()
    with ZipFile(after)as c,ZipFile(before)as p:
        m=json.loads(c.read('geometry-receipt.json'));proof=m['composition']['stormcatchBasin']['regions']
        # All candidate floor and new extras from actual native raw state
        # decoding, no acceptance from plan-only terrain height.
        for n,indices in sorted(jobs.items()):
            rr=records(c.read(n));oldr=records(p.read(n));rx,rz=map(int,n[9:-4].split('.'))
            for idx in sorted(indices):
                cx,cz=rx*32+idx%32,rz*32+idx//32;actual=raw_states(rr[idx]);prior=raw_states(oldr[idx])if idx in oldr else {}
                if n in proof and idx in proof[n]['changedPackets']:
                    need(all(actual.get(k)==v for k,v in prior.items()),'independent old raw block changed')
                    sourceOld+=len(prior)
                local=defaultdict(dict)
                for (x,y,z),s in actual.items():local[cx*16+x,cz*16+z][y]=s['Name']
                for (x,z),ys in local.items():
                    i,j=x-X,z-Z
                    if 0<=i<H.shape[1] and 0<=j<H.shape[0] and H[j,i]:
                        Y=int(T[j,i]);need(all(ys.get(y)==terrain(x,y,z,Y)for y in range(Y-19,Y+1))and not any(y<Y-19 for y in ys),'actual encoded terrain column differs')
                        nativeFloor+=20
                        FLOOR=int(effective[j,i]);occupied[j,i]=all(ys.get(y,'minecraft:air')in FLORA|{'minecraft:air'}for y in (FLOOR+1,FLOOR+2))
                        for y in ys:
                            if y>Y:actualExtra.add((x,y,z));need(extra.get((x,y,z))==ys[y],'unknown added architecture or tree state')
                        if any((x+a,z+b)in boundary for a,b in D8):cols[x,z]=ys
                    elif (x,z)in boundary or any((x,y,z)in extra for y in ys):
                        cols[x,z]=ys
                        for y in ys:
                            if (x,y,z)in extra:actualExtra.add((x,y,z));need(extra[x,y,z]==ys[y],'actual old-rim addition differs')
        need(nativeFloor==150537*20 and actualExtra==set(extra)and sourceOld==213442,'independent actual all-floor/extra/old census differs')
    def stands(ys):
        solid={y:m for y,m in ys.items()if m not in FLORA}
        return {y+1 for y,m in solid.items()if m!='minecraft:water' and y+1 not in solid and y+2 not in solid}
    edges=set();diagonal=set();contacts=0
    for (x,z),ys in cols.items():
        i,j=x-X,z-Z
        if not(0<=i<H.shape[1] and 0<=j<H.shape[0] and H[j,i]):continue
        for a,b in D8:
            if (x+a,z+b)not in boundary:continue
            other=cols[(x+a,z+b)]
            if (a,b)in D4:contacts+=len(set(ys)&set(other))
            for y in stands(ys):
                for y0 in stands(other):
                    if abs(y-y0)<=1:
                        (edges if (a,b)in D4 else diagonal).add(((x,y,z),(x+a,y0,z+b)))
    need(edges=={tuple(map(tuple,v))for v in planned},'actual physical old/new D4 connections differ: '+str(sorted(edges)))
    need(all(293<=p[2]<=309 and 293<=q[2]<=309 for p,q in diagonal),'actual direct diagonal dry transition outside intended gate')
    need(contacts>0,'new native solid contact not found')
    # Actual 20-block full columns, all adjacent native floor heights <=1
    # before trees/structure; prove broad dry traversal with actual headroom.
    seeds=[(p[0]-X,p[2]-Z)for p,q in edges if occupied[p[2]-Z,p[0]-X]]
    seen=set(seeds);queue=deque(seeds)
    while queue:
        i,j=queue.popleft()
        for a,b in D4:
            ii,jj=i+a,j+b
            if (ii,jj)not in seen and occupied[jj,ii]and abs(int(effective[jj,ii])-int(effective[j,i]))<=1:
                # Extra blocks at y+2/y+3 may obstruct slope step; native
                # feet/headroom are exact actual states, conservative check.
                y,y0=int(effective[j,i])+1,int(effective[jj,ii])+1
                if (y0==y+1 and (i+X,y+2,j+Z)in extra) or (y0==y-1 and (ii+X,y+1,jj+Z)in extra):continue
                seen.add((ii,jj));queue.append((ii,jj))
    need(len(seen)==150420,'actual broad reachable basin floor differs')
    probes=0
    for i,j in seen:
        y=int(effective[j,i])
        for a,b in D8:
            ii,jj=i+a,j+b;probes+=1
            if H[jj,ii]:need(int(effective[jj,ii])>=y-3,'actual new floor diagonal has unsupported fall')
            else:
                ys=cols[ii+X,jj+Z];need(any(v not in FLORA|{'minecraft:water'} and q>=y-3 for q,v in ys.items()),'actual new basin boundary has unsupported fall')
    need(probes==150420*8,'incomplete native floor safety census')
    # All actual extra blocks connected by face to native new terrain or
    # original terrain. For original-rim ramp additions, old column is
    # actual prior top; candidate cols includes every extra root column.
    roots=set()
    for x,y,z in actualExtra:
        i,j=x-X,z-Z
        for a,b,c in D6:
            xx,yy,zz=x+a,y+b,z+c;ii,jj=xx-X,zz-Z
            if 0<=ii<H.shape[1] and 0<=jj<H.shape[0]:
                if H[jj,ii]and int(T[jj,ii])-19<=yy<=int(T[jj,ii]):roots.add((x,y,z))
                elif not H[jj,ii]and O[jj,ii]!=-999 and yy==int(O[jj,ii]):roots.add((x,y,z))
    seenExtra=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for a,b,c in D6:
            p=x+a,y+b,z+c
            if p in actualExtra and p not in seenExtra:seenExtra.add(p);q.append(p)
    need(seenExtra==actualExtra,'actual authored tree/architecture extra volume not six-face rooted')
    return {'schema':'origins/stormcatch-actual-native-full-boundary-and-floor/1','archive':scope,'before':BASE,'actualNativeGroundBlocksIndependent':nativeFloor,'actualExactExtraBlocksIndependent':len(actualExtra),'actualAllExtraBlocksRooted':len(seenExtra),'actualExtraRootContacts':len(roots),'actualOldRawStatesIndependentExact':sourceOld,'actualNativeSolidFaceContactVoxels':contacts,'actualAllD4OldNewDryContacts':sorted(edges),'actualAllDiagonalOldNewDryContacts':sorted(diagonal),'actualNoDryConnectionOutsideBroadGate':True,'actualNativeGroundFootingQuartsNotUsed':True,'actualNewNativeFloorStances':int(occupied.sum()),'actualNewBasinFloorConnectedStances':len(seen),'actualFloorConnectedPercent':100*len(seen)/150537,'actualNewFloorD8SupportSafetyProbes':probes,'actualUnsupportedNewFloorFallsAboveThree':0,'nativeActivation':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
