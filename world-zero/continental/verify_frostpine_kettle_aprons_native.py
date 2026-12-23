"""Independent exact whole V2 cirque terrain, tree and historical retention."""
from frostpine_kettle_aprons import *
CAND='f00337ede9d3fc3a88fc22a3a556fbfec15f86f414b5267a7493f237fe2c5dd1'
def audit(old,parent,prior,candidate,surface,guards,topo):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior,candidate,surface))==(OLD,V7,V1,CAND,SURFACE),'wrong exact V2 cirque ancestry')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,guard)
    with ZipFile(parent)as a,ZipFile(prior)as b,ZipFile(candidate)as c:history=wide(a,*C,R);v1=wide(b,*C,R);native=wide(c,*C,R)
    expected,delta,buttress,trees,tree_geometries,oldtrees=sculpt(v1,H,F0,B,T,wall,lo,X,Z,extra)
    need(native==expected and all(native.get(q)==v for q,v in history.items()),'actual native geometry/old historical state differs')
    added=native.keys()-history.keys();need(len(added)==266391 and all(p[::2]not in guard for p in added),'wrong native added/protected census')
    ground=set()
    for j,i in np.argwhere(H):
        x,z=int(i+X),int(j+Z);Y=int(T[j,i])+delta.get((x,z),0)if F0[j,i]else int(wall[j,i])
        for y in range(int(lo[j,i]),Y+1):
            q=x,y,z;need(q in native and native[q]['Name']!='minecraft:air','actual rooted terrain not contiguous')
            ground.add(q)
    rootset={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in history for i,j,k in D6)};seen=set(rootset);queue=deque(rootset)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual native apron/strata/tree mass not rooted')
    report=proof(history,v1,native,H,F0,B,T,X,Z,delta,trees,tree_geometries)
    ng=native_dry_graph(solids(native));oldg=native_dry_graph(solids(history));diag=set()
    for x,y,z in oldg:
        for i,j in D8:
            if(i,j)in D4:continue
            xx,zz=x+i,z+j;ii,jj=xx-X,zz-Z
            if not(0<=ii<H.shape[1]and 0<=jj<H.shape[0]and H[jj,ii]):continue
            for q in range(y-1,y+2):
                if(xx,q,zz)in ng:diag.add(((x,y,z),(xx,q,zz)))
    need(len(diag)==21 and all(-1682<=p[0]<=-1668 and -636<=q[2]<=-632 for p,q in diag),'actual diagonal gate escape')
    return {'schema':'origins/frostpine-kettle-aprons-whole-native/1','archive':CAND,'actualIndependentHistoricalRawStatesCompared':len(history),'actualAllAddedNativeBlocksRooted':len(seen),'actualNativeOldFaceRootContacts':len(rootset),'actualContiguousGroundBlocks':len(ground),'actualAdditionalNativeArchitectureAndTrees':len(added-ground),'actualAllDiagonalOldNewContacts':sorted(diag),**report,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior','candidate','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
