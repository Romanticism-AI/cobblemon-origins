"""Exact independent actual native glacial rib proof."""
from frostpine_glacial_ribs import *
CAND='423d7b084f73f071ce6298def284929e5c2fa026f7146e7314f85eb2a17dc3eb'
def audit(old,parent,v1,v2,v3,v4,prior,candidate,surface,guards,topo):
    need(h(candidate.read_bytes())==CAND,'wrong exact native glacial rib archive')
    hist,r,H,F0,T2,wall,X,Z,delta,track,treeproof,guard=baseline(old,parent,v1,v2,v3,v4,prior,surface,guards,topo)
    with ZipFile(candidate)as a:native=wide(a,*C,R)
    need(all(native.get(q)==v for q,v in r.items()) and all(native.get(q)==v for q,v in hist.items()),'actual prior exact raw value changed')
    new=native.keys()-r.keys()
    need(all(p[::2]not in guard and H[p[2]-Z,p[0]-X]for p in new),'actual glacial rib protected raw scope changed')
    added=native.keys()-hist.keys()
    rootset={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in hist for i,j,k in D6)};seen=set(rootset);queue=deque(rootset)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual new native rock detached')
    oldside={p:v for p,v in r.items()if not(0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0]and H[p[2]-Z,p[0]-X])}
    need(all(native.get(p)==v for p,v in oldside.items()),'actual original safety eaves changed')
    need(all(native.get(p)==v for t in treeproof for p,v in t.items()),'old grove raw states changed')
    report=review(hist,r,native,H,F0,T2,X,Z,delta,track)
    return {'schema':'origins/frostpine-glacial-ribs-whole-native/1','archive':CAND,'actualIndependentHistoricalRawExact':len(hist),'actualPreviousV5ExactRaw':len(r),'actualIndependentOldSideRawStatesExact':len(oldside),'actualIndependentAddedNativeBlocks':len(new),'actualAllNewTerrainAndEavesBlocksRooted':len(seen),'actualHistoricalNativeFaceRootContacts':len(rootset),'actualAllV5GroveBlocksExact':sum(len(t)for t in treeproof),**report,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','v2','v3','v4','prior','candidate','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
