"""Independent actual whole Articuno kettle native raw/footing proof."""
from frostpine_kettle_cirque import *
CAND='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
def audit(old,parent,candidate,surface,guards,topo):
    need(tuple(h(p.read_bytes())for p in(old,parent,candidate,surface))==(OLD,V7,CAND,SURFACE),'wrong exact native kettle ancestor/candidate')
    g0=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,g0)
    with ZipFile(parent)as a,ZipFile(candidate)as b:r=wide(a,*C,R);n=wide(b,*C,R)
    need(all(n.get(q)==v for q,v in r.items()),'historical native raw cell differs')
    added=n.keys()-r.keys();need(len(added)==256870 and all(q[::2]not in g0 for q in added),'wrong added/protected census')
    grounds=set()
    for j,i in np.argwhere(H):
        x,z=int(i+X),int(j+Z);Y=int(T[j,i]if F0[j,i]else wall[j,i])
        for q in range(int(lo[j,i]),Y+1):
            p=x,q,z;need(n.get(p)==state_cirque(material(x,q,z,Y,not F0[j,i])),'actual exact native kettle terrain mismatch')
            grounds.add(p)
    need(grounds|extra.keys()==added and all(n[p]==state_cirque(v)for p,v in extra.items()),'actual exact native old/new block scope differs')
    # Every native added voxel participates in one grounded face-connected
    # basin mass rooted at actual historical native rock contacts.
    rootset={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in r for i,j,k in D6)};seen=set(rootset);queue=deque(rootset)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual kettle native ground/extra detached from old world')
    report=localproof(r,n,H,F0,B,T,X,Z);s=solids(n);ng=native_dry_graph(s);d=distances(ng,START)
    floor=set();shield=set();other=set()
    for p in ng:
        x,y,z=p;i,j=x-X,z-Z
        if not(0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i]):continue
        if F0[j,i]and y==int(T[j,i])+1:floor.add(p)
        elif B[j,i]:shield.add(p)
        else:other.add(p)
    need(floor<=d.keys()and not shield&d.keys()and not other&d.keys(),'actual eligible interior floor disconnected or shield/other reachable')
    # All exact native old-new diagonal dry connections, no hidden route
    # outside intentional thirteen-column southern entrance.
    oldgraph=native_dry_graph(solids(r));diag=set()
    for x,y,z in oldgraph:
        for i,j in D8:
            if(i,j)in D4:continue
            xx,zz=x+i,z+j;ii,jj=xx-X,zz-Z
            if not(0<=ii<H.shape[1]and 0<=jj<H.shape[0]and H[jj,ii]):continue
            for q in range(y-1,y+2):
                if(xx,q,zz)in ng:diag.add(((x,y,z),(xx,q,zz)))
    need(all(-1682<=p[0]<=-1668 and -636<=q[2]<=-632 for p,q in diag),'actual diagonal gate escape')
    return {'schema':'origins/frostpine-kettle-whole-native/1','archive':CAND,'actualIndependentHistoricalRawStatesCompared':len(r),'actualAllNativeAddedBlocksRooted':len(seen),'actualNativeOldFaceRootContacts':len(rootset),'actualNativeTerrainBlocks':len(grounds),'actualNativeExtraBlocks':len(extra),'actualEligibleInteriorFloorStances':len(floor),'actualEligibleInteriorFloorAllConnected':len(floor&d.keys()),'actualReachableMoraineShieldStances':0,'actualReachableNonFloorStances':0,'actualAllDiagonalOldNewContacts':sorted(diag),**report,'nativeActivation':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','candidate','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
