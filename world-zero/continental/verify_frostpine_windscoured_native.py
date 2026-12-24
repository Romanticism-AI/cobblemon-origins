"""Independent whole native wind-scoured trail and grove proof."""
from frostpine_windscoured_trail import *
CAND='883395167d3746e479e57cdcf62d7f0c9b5aba1f83b7987591615e3e6f19b3b3'
def audit(old,parent,v1,v2,v3,prior,candidate,surface,guards,topo):
    need(tuple(h(p.read_bytes())for p in(old,parent,v1,v2,v3,prior,candidate,surface))==(OLD,V7,V1,V2,V3,V4,CAND,SURFACE),'wrong exact native wind-trail ancestry')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,guard)
    with ZipFile(v1)as a:r1=wide(a,*C,R)
    _,ed,bt,trees,tree_geometry,oldtrees=aprons(r1,H,F0,B,T,wall,lo,X,Z,extra);T2=T.copy()
    for(x,z),v in ed.items():T2[z-Z,x-X]+=v
    with ZipFile(v2)as a:r2=wide(a,*C,R)
    _,shape,wallmat,newroots,newtree,oldt,iso=slumps(r2,H,F0,B,T2,wall,lo,X,Z,extra,trees,tree_geometry)
    with ZipFile(parent)as a,ZipFile(prior)as b,ZipFile(candidate)as c:hist=wide(a,*C,R);r=wide(b,*C,R);native=wide(c,*C,R)
    expected,delta,paint,rootrecords,treeproof,original_tree,track=sculpt(r,H,F0,B,T2,X,Z,newroots,newtree)
    need(native==expected and all(native.get(q)==v for q,v in hist.items()),'actual old raw or native trail candidate differs')
    added=native.keys()-hist.keys();need(len(added)==270149 and all(p[::2]not in guard for p in added),'actual native added/guard census')
    # Verify actual V4 old-side fixed eave states are carried forward
    # exactly, not merely original historical old state values.
    oldside={p:v for p,v in r.items() if not(0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0]and H[p[2]-Z,p[0]-X])}
    need(all(native.get(p)==v for p,v in oldside.items()),'actual old-side safety states changed')
    ground=set()
    for j,i in np.argwhere(H):
        x,z=int(i+X),int(j+Z);Y=(int(T2[j,i])+delta.get((x,z),0))if F0[j,i]else int(wall[j,i])
        for q in range(int(lo[j,i]),Y+1):
            p=x,q,z;need(p in native and native[p]['Name']!='minecraft:air','actual contiguous snow-drift floor differs');ground.add(p)
    rootset={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in hist for i,j,k in D6)};seen=set(rootset);queue=deque(rootset)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual native drift/tree/rock mass detached')
    report=review(hist,r,native,H,F0,B,T2,X,Z,delta,paint,rootrecords,treeproof,original_tree,track)
    def contacts(raw):
        g=native_dry_graph(solids(raw));cards=set();diags=set()
        for x,y,z in g:
            i,j=x-X,z-Z
            if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or H[j,i]:continue
            for a,b in D8:
                if not H[j+b,i+a]:continue
                for q in range(y-1,y+2):
                    if(x+a,q,z+b)in g:(cards if(a,b)in D4 else diags).add(((x,y,z),(x+a,q,z+b)))
        return cards,diags
    before,after=contacts(r),contacts(native);need(before==after and len(after[0])==15 and len(after[1])==21,'actual native old/new perimeter gate contacts differ')
    return {'schema':'origins/frostpine-windscoured-whole-native/1','archive':CAND,'actualIndependentHistoricalRawExact':len(hist),'actualIndependentOldSideRawStatesExact':len(oldside),'actualAllNewTerrainAndEavesBlocksRooted':len(seen),'actualHistoricalNativeFaceRootContacts':len(rootset),'actualNativeContiguousGroundBlocks':len(ground),'actualNativeNonFloorExtras':len(added-ground),'actualOldNewPerimeterContactsExact':[15,21],**report,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','v2','v3','prior','candidate','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
