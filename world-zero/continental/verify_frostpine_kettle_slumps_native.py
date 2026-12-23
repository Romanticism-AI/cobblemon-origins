"""Independent actual full native V3 kettle wall/trees/footing audit."""
from frostpine_kettle_slumps import *
CAND='5832be2ec53f3526b9c772e4a966ad491626137d0f4ff7d3f8d6980e8317d917'
def audit(old,parent,v1,prior,candidate,surface,guards,topo):
    need(tuple(h(p.read_bytes())for p in(old,parent,v1,prior,candidate,surface))==(OLD,V7,V1,V2,CAND,SURFACE),'wrong exact V3 native kettle ancestry')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,guard)
    with ZipFile(v1)as a:r1=wide(a,*C,R)
    _,delta,bt,trees,tree_geometry,oldtrees=aprons(r1,H,F0,B,T,wall,lo,X,Z,extra);T2=T.copy()
    for(x,z),v in delta.items():T2[z-Z,x-X]+=v
    with ZipFile(parent)as a,ZipFile(prior)as b,ZipFile(candidate)as c:hist=wide(a,*C,R);r=wide(b,*C,R);native=wide(c,*C,R)
    expected,shape,wallmat,newroots,newtree,oldt,iso=sculpt(r,H,F0,B,T2,wall,lo,X,Z,extra,trees,tree_geometry)
    need(native==expected and all(native.get(q)==v for q,v in hist.items()),'actual historical raw or expected slumps/tree differ')
    added=native.keys()-hist.keys();need(len(added)==269551 and all(p[::2]not in guard for p in added),'actual V3 added/protected census differs')
    ground=set()
    for j,i in np.argwhere(H):
        x,z=int(i+X),int(j+Z);Y=int(T2[j,i]if F0[j,i]else wall[j,i])
        for y in range(int(lo[j,i]),Y+1):
            p=x,y,z;need(p in native and native[p]['Name']!='minecraft:air','actual native contiguous terrain mismatch');ground.add(p)
    rootset={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in hist for i,j,k in D6)};seen=set(rootset);queue=deque(rootset)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual wall slump/tree terrain detached')
    result=review(hist,r,native,H,F0,B,T2,X,Z,newroots,newtree)
    ng=native_dry_graph(solids(native));oldg=native_dry_graph(solids(hist));diag=set()
    for x,y,z in oldg:
        for i,j in D8:
            if (i,j)in D4:continue
            xx,zz=x+i,z+j;ii,jj=xx-X,zz-Z
            if not(0<=ii<H.shape[1]and 0<=jj<H.shape[0]and H[jj,ii]):continue
            for q in range(y-1,y+2):
                if(xx,q,zz)in ng:diag.add(((x,y,z),(xx,q,zz)))
    need(len(diag)==21 and all(-1682<=p[0]<=-1668 and -636<=q[2]<=-632 for p,q in diag),'actual diagonal gate escape')
    return {'schema':'origins/frostpine-kettle-slumps-whole-native/1','archive':CAND,'actualHistoricalRawStatesExact':len(hist),'actualAllAddedNativeBlocksRooted':len(seen),'actualNativeOldFaceRootContacts':len(rootset),'actualNativeContiguousGroundBlocks':len(ground),'actualNonFloorNativeExtras':len(added-ground),'actualAllDiagonalOldNewContacts':sorted(diag),**result,'nativeActivation':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','prior','candidate','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
