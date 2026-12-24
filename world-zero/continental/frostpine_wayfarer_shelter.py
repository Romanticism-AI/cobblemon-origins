"""Hand-authored Wayfarer's Rest, exact glacial candidate; no active services."""
from frostpine_glacial_ribs import *
from frostpine_glacial_ribs import baseline as v5_baseline
V6='423d7b084f73f071ce6298def284929e5c2fa026f7146e7314f85eb2a17dc3eb'
CX,CZ,Y=-1693,-660,84
def sculpt(r,H,F0,X,Z,guard):
    n=dict(r);cols=defaultdict(list)
    for x,y,z in r:cols[x,z].append(y)
    def top(u,v):return max(cols[CX+u,CZ+v])
    paint={}
    def put(u,y,v,m,replace=False):
        x,z=CX+u,CZ+v;q=(x,y,z)
        need(H[z-Z,x-X]and F0[z-Z,x-X]and (x,z)not in guard,'shelter outside exact unprotected native floor')
        need(replace or q not in r,'shelter collides with prior raw native state')
        n[q]={'Name':'minecraft:'+m};paint[q]=m
    # Foundation follows the two existing levels. Interior support remains
    # at actual original height, so no raised artificial slab of walkable terrain.
    for v in range(-3,4):
        for u in range(-4,5):
            t=top(u,v)
            need(t in (83,84),'native shelter foundation mismatch')
            put(u,t,v,'stone_bricks'if abs(u)==4 or abs(v)==3 else 'polished_tuff'if abs(u)<=1 else'tuff_bricks',True)
            border=abs(u)==4 or abs(v)==3
            if not border:continue
            # East door, and slit windows at shoulder height. West end is
            # the thick windward wall, roof anchored by four timber uprights.
            if u==4 and abs(v)<=1:continue
            corner=abs(u)==4 and abs(v)==3
            for q in range(t+1,Y+4):
                if q==Y+2 and abs(v)==3 and u in(-2,1)and not corner:continue
                m='stripped_spruce_log'if corner else 'tuff_bricks'if q<=Y+1 else 'stone_bricks'
                if q==Y+3 and not corner:m='polished_andesite'
                put(u,q,v,m)
    # Three-wide east entry, lintel and pale keystone. Gable infill
    # is actual masonry, not a vector facade.
    for v in (-1,0,1):put(4,Y+3,v,'calcite'if v==0 else 'stone_bricks')
    for u in (-4,4):
        for v in range(-2,3):
            h=Y+7-abs(v)
            for q in range(Y+4,h):
                put(u,q,v,'spruce_planks'if abs(v)<2 else 'stone_bricks')
    # Pitched overhanging roof, solid stepped native block profile.
    # Dark roof and edge line, with small asymmetrical snow caps.
    for v in range(-4,5):
        for u in range(-5,6):
            h=Y+7-abs(v)
            put(u,h,v,'dark_oak_planks'if abs(u)==5 or abs(v)==4 else 'spruce_planks')
            if (u in(-4,-3,-2,-1)and v in(-1,0,1))or (u in(1,2)and v==-2):
                put(u,h+1,v,'snow_block')
    # Compact hearth in rear interior, two solid low benches and
    # narrow native stone approach. No interactive actuators.
    # Keep benches full 3 high to prevent artificial high stance,
    # use a single stone material on the existing floor for the hearth.
    for u,v,m in [(-3,0,'andesite'),(-3,-1,'polished_andesite'),(-3,1,'polished_andesite')]:
        put(u,top(u,v),v,m,True)
    for u in range(5,13):
        for v in (-1,0,1):
            if (u>=10 and v!=0):continue
            put(u,top(u,v),v,'polished_tuff'if v==0 else'tuff_bricks',True)
    return n,paint

def build(old,parent,v1,v2,v3,v4,v5,prior,surface,guards,topo,out):
    need(h(prior.read_bytes())==V6,'wrong exact V6 glacial parent')
    hist,v5r,H,F0,T2,wall,X,Z,delta,track,treeproof,guard=v5_baseline(old,parent,v1,v2,v3,v4,v5,surface,guards,topo)
    with ZipFile(prior)as a:r=wide(a,*C,R)
    n,paint=sculpt(r,H,F0,X,Z,guard)
    edits={p:n.get(p)for p in r.keys()|n.keys()if r.get(p)!=n.get(p)}
    added=n.keys()-r.keys()
    need(not edits.keys()&hist.keys()and all(n.get(p)==v for t in treeproof for p,v in t.items()),'prior historical/tree state changed')
    # Raw support/solidity check. Native geometry will be independently
    # rebuilt and compared exactly after writing packets.
    seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in r for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'new shelter contains detached voxels')
    # Use the same historical graph proof; compare directly to V5 for
    # historical 26,447 distances and exact original gate contacts.
    report=review(hist,v5r,n,H,F0,T2,X,Z,delta,track)
    g=native_dry_graph(solids(n));d=distances(g,START)
    seats=[(CX+u, max(y for x,y,z in r if (x,z)==(CX+u,CZ+v))+1,CZ+v)for u,v in ((0,0),(2,1),(-2,1),(5,0))]
    need(all(p in d for p in seats),'actual shelter interior unreachable')
    by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in edits.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    results={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong exact native prior region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);packets=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);before=parse_chunk(payload(op[idx]),cx,cz,**opts);after=dict(before)
                for q,v in ed.items():after[q]=v['Name']
                packets[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(packets[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb.get(q)==v for q,v in ed.items()),'actual native shelter delta differs')
                count['added']+=len(bb.keys()-src.keys());count['materialChanges']+=len(ed)-len(bb.keys()-src.keys())
            rr=rebuild(orig,packets)
            need(records(rr)==packets and rr[4096:8192]==orig[4096:8192] and all(packets[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet changed')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added'];zip_item(dst,name,rr);results[name]={'sourceRegion':h(orig),'targetRegion':h(rr),'changedPackets':sorted(by[name]),**count}
        need(sum(v['added']for v in results.values())==len(added),'encoded shelter census mismatch')
        meta['dry_blocks']+=len(added)
        report={'schema':'origins/frostpine-wayfarers-rest-native/1','base':V6,'name':'Wayfarer’s Rest','actualNativeAddedRoofMasonryBlocks':len(added),'actualNewOnlyFloorMaterialChanges':len(edits)-len(added),'actualHistoricalAndSafetyStatesUnchanged':True,'actualShelterInteriorAndEntranceStances':[[*p,d[p]]for p in seats],**report,'regions':results,'nativeActivation':False,'visualApproval':False}
        meta['composition']['frostpineWayfarerShelter']=report;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native Wayfarers Rest, hand-authored glacial shelter and approach.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n,'actual encoded shelter raw differs')
    return {'archive':h(out.read_bytes()),**report}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','v2','v3','v4','v5','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
