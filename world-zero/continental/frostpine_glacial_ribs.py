"""Actual deep glacial flanks with asymmetrical integrated rock ribs, OFF."""
from frostpine_windscoured_trail import *
from frostpine_windscoured_trail import sculpt as trail
V5='883395167d3746e479e57cdcf62d7f0c9b5aba1f83b7987591615e3e6f19b3b3'
def sculpt_ribs(r,H,F0,T2,wall,X,Z,delta,track,treeproof,guard):
    n=dict(r);protected={(x+u,z+v)for x,y,z in track for u in range(-4,5)for v in range(-4,5)}|{(x+u,z+v)for t in treeproof for x,y,z in t for u in range(-2,3)for v in range(-2,3)}
    cols=defaultdict(list)
    for x,y,z in r:cols[x,z].append(y)
    # broad overlapping strata ramps with visible asymmetric rock ribs, protect gate and exact tracks.
    rows=[(1,-675,14,13),(-1,-668,17,13),(1,-705,19,16),(-1,-706,18,18),(1,-735,20,18),(-1,-735,16,23)]
    shape={}
    for side,zc,w,maxk in rows:
     for z in range(zc-w,zc+w+1):
      j=z-Z
      if not(1<=j<H.shape[0]-1):continue
      xs=np.nonzero(H[j])[0]
      if not len(xs):continue
      edge=int((xs.min()if side==1 else xs.max())+X)
      if not(0<=edge+side-X<H.shape[1]):continue
      rim=int(wall[j,edge+side-X])
      kmax=int(maxk*(max(0.,1-((z-zc)/w)**2))**.6)
      for k in range(3,kmax+1):
       x=edge+side*k;i=x-X
       if not(0<=i<H.shape[1])or not F0[j,i]or (x,z)in protected or(x,z)in guard:continue
       Y=int(T2[j,i])+delta.get((x,z),0);top=max(cols[x,z]);target=min(rim-5,int(Y+4+(rim-Y-8)*((kmax-k+1)/max(1,kmax-2))**1.3))
       if target-top<1 or target-Y<4 or any((x,q,z)not in n for q in range(Y+1,top+1)):continue
       shape[x,z]=(top,target)
       for y in range(top+1,target+1):
        bed=y-(z-zc)//6-(x+1675)//9
        m='minecraft:stone'if bed<90 else'minecraft:andesite'if bed<106 else'minecraft:tuff'if bed<109 else'minecraft:andesite'
        n[x,y,z]={'Name':m}
    # Seal inaccessible floor left between central path and ribs, avoid
    # fake pockets. These cells belong solely to newly built floor.
    b=native_dry_graph(solids(n));e=distances(b,START)
    iso={p for p in b if 0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0] and F0[p[2]-Z,p[0]-X] and p[1]==int(T2[p[2]-Z,p[0]-X])+delta.get(p[::2],0)+1 and p not in e}
    need(len(iso)==143,'actual isolated floor gap differs')
    for x,y,z in iso:
        need((x,z)not in protected,'actual protected tree/trail footprint isolated')
        for q in range(y,y+5):
            if(x,q,z)not in n:n[x,q,z]={'Name':'minecraft:andesite'if q<y+3 else'minecraft:tuff'}
    return n,shape,iso
def review(hist,r,n,H,F0,T2,X,Z,delta,track):
    a0=native_dry_graph(solids(hist));a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d0,d,e=distances(a0,START),distances(a,START),distances(b,START)
    boundaries={p for p in d0 if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need(len(d0)==26447 and len(d)==36781 and len(boundaries)==588 and all(e.get(p)==v for p,v in d0.items())and not(e.keys()&a0.keys()-d0.keys()),'actual historical route changed')
    need(len(track)==117 and all(p in e for p in track)and all(q in b[p]and p in b[q]for p,q in zip(track,track[1:])),'actual path not reciprocally connected')
    s=solids(n);probes=0;bad=[];high=[]
    for x,y,z in e:
        i,j=x-X,z-Z
        if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or not any(H[j+b0,i+a0]for a0,b0 in D8+((0,0),)):continue
        if H[j,i]and(not F0[j,i]or y>int(T2[j,i])+delta.get((x,z),0)+1):high.append((x,y,z))
        for u,v in D8:
            xx,zz=x+u,z+v;probes+=1
            if (xx,y,zz)in s or(xx,y+1,zz)in s:continue
            if not any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)):bad.append((x,y,z,u,v))
    floor={p for p in b if 0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0] and F0[p[2]-Z,p[0]-X] and p[1]==int(T2[p[2]-Z,p[0]-X])+delta.get(p[::2],0)+1}
    need(not high and not bad and floor<=e.keys(),'actual disconnected floor/high or unsafe fall')
    def contacts(g):
        cards=set();diags=set()
        for x,y,z in g:
            i,j=x-X,z-Z
            if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or H[j,i]:continue
            for u,v in D8:
                if not H[j+v,i+u]:continue
                for q in range(y-1,y+2):
                    if(x+u,q,z+v)in g:(cards if(u,v)in D4 else diags).add(((x,y,z),(x+u,q,z+v)))
        return cards,diags
    before,after=contacts(a),contacts(b);need(before==after and len(after[0])==15 and len(after[1])==21,'actual native old/new perimeter contact changed')
    return {'actualHistoricalLocalDryDistancesExact':len(d0),'actualPriorReachableStances':len(d),'actualNewReachableStances':len(e),'actualOldBoundaryStancesExact':len(boundaries),'actualEligibleFloorAllConnected':len(floor),'actualNewlyReachableHighStances':0,'actualWholeKettleFacingD8Probes':probes,'actualNewOrOldNewOrKettleFacingUnsafeFalls':0,'actualOldNewPhysicalGateContactsExact':[15,21],'actualTrailReciprocalPositionsExact':len(track)}
def baseline(old,parent,v1,v2,v3,v4,prior,surface,guards,topo):
    need(tuple(h(p.read_bytes())for p in(old,parent,v1,v2,v3,v4,prior,surface))==(OLD,V7,V1,V2,V3,V4,V5,SURFACE),'wrong exact Kettle glacial rib ancestry')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,guard)
    with ZipFile(v1)as a:r1=wide(a,*C,R)
    _,ed,bt,trees,tree_geometry,oldtrees=aprons(r1,H,F0,B,T,wall,lo,X,Z,extra);T2=T.copy()
    for(x,z),v in ed.items():T2[z-Z,x-X]+=v
    with ZipFile(v2)as a:r2=wide(a,*C,R)
    _,shape,wallmat,newroots,newtree,oldt,iso=slumps(r2,H,F0,B,T2,wall,lo,X,Z,extra,trees,tree_geometry)
    with ZipFile(v4)as a:r4=wide(a,*C,R)
    _,delta,paint,rootrecords,treeproof,original_tree,track=trail(r4,H,F0,B,T2,X,Z,newroots,newtree)
    with ZipFile(parent)as a,ZipFile(prior)as b:hist=wide(a,*C,R);r=wide(b,*C,R)
    return hist,r,H,F0,T2,wall,X,Z,delta,track,treeproof,guard
def build(old,parent,v1,v2,v3,v4,prior,surface,guards,topo,out):
    hist,r,H,F0,T2,wall,X,Z,delta,track,treeproof,guard=baseline(old,parent,v1,v2,v3,v4,prior,surface,guards,topo)
    n,shape,iso=sculpt_ribs(r,H,F0,T2,wall,X,Z,delta,track,treeproof,guard)
    edits={p:n.get(p)for p in r.keys()|n.keys()if r.get(p)!=n.get(p)};added=n.keys()-r.keys()
    need(edits.keys()==added and len(shape)==1870 and all(p[::2]not in guard and H[p[2]-Z,p[0]-X]for p in edits),'prior/protected raw state changed')
    seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in r for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual new rooted rib geometry detached')
    report=review(hist,r,n,H,F0,T2,X,Z,delta,track)
    by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    results={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong exact prior native region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);before=parse_chunk(payload(op[idx]),cx,cz,**opts);after=dict(before)
                for q,v in ed.items():
                    if v is None:need(q in after,'prior newly authored spruce cell missing');del after[q]
                    else:after[q]=v['Name']
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb.get(q)==v for q,v in ed.items()),'actual native trail/drift/tree delta differs')
                count['added']+=len(bb.keys()-src.keys());count['removed']+=len(src.keys()-bb.keys());count['materialChanges']+=len(ed)-len(bb.keys()-src.keys())-len(src.keys()-bb.keys())
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet changed')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,name,rr);results[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        need(sum(v['added']for v in results.values())==len(added) and sum(v['removed']for v in results.values())==0 and sum(v['materialChanges']for v in results.values())==0,'actual rock mass delta census differs')
        meta['dry_blocks']+=len(added);record={'schema':'origins/frostpine-kettle-native-glacial-ribs/1','base':V5,'actualAddedRootedNativeVoxels':len(added),'actualNewGlacialRibColumns':len(shape),'actualSealedIsolatedFloorPositions':len(iso),'actualHistoricalAndSafetyStatesUnchanged':True,'actualProtectedColumnsUntouched':True,'regions':results,**report,'nativeActivation':False,'visualApproval':False}
        meta['composition']['frostpineGlacialRibs']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native broad sidewall glacial ribs, rooted stone strata and preserved trail.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and review(hist,r,after,H,F0,T2,X,Z,delta,track)==report,'actual native rock geometry or topology differs')
    return {'archive':h(out.read_bytes()),**record}

if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','v2','v3','v4','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
