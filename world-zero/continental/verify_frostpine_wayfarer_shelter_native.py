"""Independent raw/route checks for the hand-authored OFF shelter."""
from frostpine_wayfarer_shelter import *
CAND='3a6233531c29778a57119169b3b6aaa2b14f95638524ac0ebdb48da7e8e31859'
def audit(old,parent,v1,v2,v3,v4,v5,prior,candidate,surface,guards,topo):
    need((h(prior.read_bytes()),h(candidate.read_bytes()))==(V6,CAND),'wrong exact shelter archives')
    hist,v5r,H,F0,T2,wall,X,Z,delta,track,treeproof,guard=v5_baseline(old,parent,v1,v2,v3,v4,v5,surface,guards,topo)
    with ZipFile(prior)as a,ZipFile(candidate)as b:r=wide(a,*C,R);n=wide(b,*C,R)
    need(all(n.get(p)==v for p,v in hist.items())and all(n.get(p)==v for t in treeproof for p,v in t.items()),'historical/grove raw cells changed')
    edits={p for p in n.keys()|r.keys()if n.get(p)!=r.get(p)}
    added=n.keys()-r.keys();removed=r.keys()-n.keys()
    need((len(added),len(removed),len(edits)-len(added))==(223,0,80),'new native shelter delta differs')
    need(not edits&hist.keys()and all(H[z-Z,x-X]and (x,z)not in guard for x,y,z in edits),'historical/protected edit')
    seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in r for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            q=x+i,y+j,z+k
            if q in added and q not in seen:seen.add(q);queue.append(q)
    need(seen==added,'actual detached structure cells')
    # Independently observe both dry floor levels, physical access,
    # clear 3-block interior headroom and native weather cover.
    g=native_dry_graph(solids(n));d=distances(g,START)
    seats=[(-1693,84,-660),(-1691,84,-659),(-1695,84,-659),(-1688,84,-660)]
    need([d.get(p)for p in seats]==[49,46,50,44],'actual shelter access distance differs')
    clear=[]
    for x,y,z in seats[:3]:
        need(all((x,q,z)not in n for q in range(y,y+3))and any(n.get((x,q,z),{}).get('Name') in ('minecraft:dark_oak_planks','minecraft:spruce_planks') for q in range(y+3,y+10)),'actual shelter clearance or roof missing')
        clear.append((x,y,z))
    proof=review(hist,v5r,n,H,F0,T2,X,Z,delta,track)
    return {'schema':'origins/frostpine-wayfarer-shelter-independent-native/1','archive':CAND,'actualNewConnectedStructuralVoxels':len(seen),'actualHistoricalRawExact':len(hist),'actualFormerNativeStatesPreserved':len(r)-80,'actualIndependentRoofedClearStances':clear,'actualInteriorAndEntranceDistances':[d[p]for p in seats],**proof,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','v2','v3','v4','v5','prior','candidate','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
