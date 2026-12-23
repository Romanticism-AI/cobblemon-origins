"""Broad integrated glacial slumps and sparse ice lenses, OFF."""
from frostpine_kettle_cirque import *
from frostpine_kettle_aprons import sculpt as aprons
V1='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
V2='f00337ede9d3fc3a88fc22a3a556fbfec15f86f414b5267a7493f237fe2c5dd1'
def sculpt(r,H,F0,B,T2,wall,lo,X,Z,extra,trees,tree_geometry):
    n=dict(r);newtree=[];newroots=[];oldt={p for v in tree_geometry for p in v};moved={(-1682,-717):(-1672,-662),(-1669,-725):(-1664,-683),(-1698,-735):(-1704,-667)}
    def floor(x,z):return int(T2[z-Z,x-X])
    # Remove only previous new spruce. Rebuild exact connected silhouettes
    # as dense crown layers, move distant rear crowns to visibly grounded lee.
    for p in oldt:n.pop(p)
    for root,v in zip(trees,tree_geometry):
     x,y,z,ht,k=root;nx,nz=moved.get((x,z),(x,z));ny=floor(nx,nz);shape={}
     for (a,b,c),s in v.items():
      if b==y+ht+1 and s['Name']=='minecraft:spruce_leaves':continue
      p=a+nx-x,b+ny-y,c+nz-z;shape[p]=s
     need(not any(p in n or not F0[p[2]-Z,p[0]-X] or p[1]<=floor(p[0],p[2])for p in shape),'actual relocated tree collision')
     rootp=(nx,ny+1,nz);seen={rootp};q=deque([rootp])
     while q:
      xx,yy,zz=q.popleft()
      for i,j,k0 in D6:
       p=xx+i,yy+j,zz+k0
       if p in shape and p not in seen:seen.add(p);q.append(p)
     need(seen==shape.keys(),'actual relocated spruce detached')
     n.update(shape);newtree.append(shape);newroots.append((nx,ny,nz,ht,len(shape)))
    need(len(newroots)==11,'wrong relocated tree cohort')
    # Irregular glacial lenses replace the continuous blue stripe. They
    # follow hand-authored ellipsoidal cut remnants along west/east face.
    wallmat={}
    for j,i in np.argwhere(B):
     x,z=int(i+X),int(j+Z)
     if not any(F0[j+b,i+a]for a,b in D8):continue
     east=x>-1675;Y=int(wall[j,i])
     for y in range(int(lo[j,i]),Y):
      p=(x,y,z);m=n.get(p,{}).get('Name')
      if m not in ('minecraft:packed_ice','minecraft:calcite'):continue
      # Clearly separated lenses with sloping edges; no full wall stripe.
      if east:lens=((z+703)/12)**2+((y-(104+(z+703)//9))/3.4)**2<=1 or ((z+663)/7)**2+((y-103)/2.2)**2<=1
      else:lens=((z+671)/11)**2+((y-(104+(z+671)//7))/3.1)**2<=1 or ((z+722)/9)**2+((y-107)/3.3)**2<=1
      if m=='minecraft:packed_ice':
       v=m if lens else 'minecraft:andesite' if (y-(z+690)//8)%9<5 else'minecraft:tuff'
      else:
       # Retain modest irregular lighter sediment lenses, darken large white sheets.
       lens2=((z+655)/13)**2+((y-96)/2.8)**2<=1 or ((z+708)/15)**2+((y-116)/3.1)**2<=1
       v=m if lens2 else'minecraft:tuff'if (y-(z+690)//8)%7<4 else'minecraft:andesite'
      if v!=m:wallmat[p]=v;n[p]={'Name':v}
    # Mid-height sidewall slumps broad, rooted, integrated masses following
    # wall row geometry and existing V2 apron. No accessible upper ledges.
    shape={}
    for side,rows in [(1,[(-690,3,8),(-689,3,10),(-688,3,12),(-687,3,14),(-686,3,15),(-685,3,15),(-684,3,16),(-683,3,15),(-682,3,15),(-681,3,14),(-680,3,12),(-679,3,10),(-678,3,8),(-677,3,7)]),
                      (-1,[(-711,3,8),(-710,3,10),(-709,3,11),(-708,3,13),(-707,3,15),(-706,3,16),(-705,3,17),(-704,3,18),(-703,3,18),(-702,3,17),(-701,3,15),(-700,3,14),(-699,3,12),(-698,3,10),(-697,3,8),(-696,3,7)])]:
     for z,kmin,kmax in rows:
      j=z-Z;xs=np.nonzero(H[j])[0];edge=int((xs.min() if side==1 else xs.max())+X);barrierx=edge+side;rim=int(wall[j,barrierx-X])
      for k in range(kmin,kmax+1):
       x=edge+side*k
       if not F0[j,x-X]:continue
       Y=floor(x,z);existing=[q for q in range(Y+1,rim+1)if(x,q,z)in n];maxY=max([Y]+existing)
       # Skip trees/glacial erratic, only extend prior genuine rock where present.
       if any(n[x,q,z]['Name']in ('minecraft:spruce_log','minecraft:spruce_leaves')for q in existing)or any((x,q,z)in extra and extra[x,q,z]not in ('minecraft:spruce_log','minecraft:spruce_leaves')for q in range(Y+1,rim+1)):continue
       height=6+min(12,max(0,kmax-k))+(z%3==0)
       target=min(rim-5,Y+height)
       if target-Y<5 or target<=maxY:continue
       if any((x,q,z)not in n for q in range(Y+1,maxY+1)):continue
       for y in range(maxY+1,target+1):
        band=y-(z+690)//7
        m='tuff'if y<=Y+2 else 'andesite'if band<96 else'tuff'if band<100 else'andesite'if band<105 else'calcite'if band<108 else'minecraft:andesite'
        if not m.startswith('minecraft:'):m='minecraft:'+m
        n[x,y,z]={'Name':m}
       shape[x,z]=(Y,target)
    # Exact isolated low pockets from first broad slumps. Seal as connected
    # moraine foreface rather than expose unreachable phantom floor.
    a0=native_dry_graph(solids(n));d0=distances(a0,START)
    iso={p for p in a0 if 0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0]and F0[p[2]-Z,p[0]-X]and p[1]==floor(p[0],p[2])+1 and p not in d0}
    need(len(iso)==34,'wrong inaccessible prototype pocket census')
    for x,y,z in iso:
     for q in range(y,y+5):
      if(x,q,z)not in n:n[x,q,z]={'Name':'minecraft:andesite'if q<y+3 else'minecraft:tuff'}
    return n,shape,wallmat,newroots,newtree,oldt,iso
def review(old,r,n,H,F0,B,T2,X,Z,newroots,newtree):
    a0=native_dry_graph(solids(old));a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d0,d,e=distances(a0,START),distances(a,START),distances(b,START)
    oldB={p for p in d0 if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d0),len(d),len(e),len(oldB))==(26447,37110,36778,588)and all(e.get(p)==v for p,v in d0.items())and oldB<=e.keys()and not(e.keys()&a0.keys()-d0.keys()),'actual historical route/terminal changed')
    proofs=[]
    for root,v in zip(newroots,newtree):
        x,Y,z,ht,k=root;seen={(x,Y+1,z)};queue=deque(seen)
        while queue:
            xx,yy,zz=queue.popleft()
            for i,j,m in D6:
                p=xx+i,yy+j,zz+m
                if p in v and p not in seen:seen.add(p);queue.append(p)
        need(seen==v.keys()and len(seen)==k and all(n[p]==s for p,s in v.items()),'actual individual moved spruce detached')
        proofs.append({'root':root,'actualPerTreeSixFaceConnectedVoxels':len(seen),'rawSha256':h(json.dumps([[p,n[p]]for p in sorted(v)],sort_keys=True).encode())})
    s=solids(n);oldhaz=[];probes=0;high=[];oldsafe=0
    for x,y,z in e:
        i,j=x-X,z-Z
        if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or not any(H[j+b0,i+a0]for a0,b0 in D8+((0,0),)):continue
        if H[j,i]and(B[j,i]or y>int(T2[j,i])+1):high.append((x,y,z))
        for i0,j0 in D8:
            xx,zz=x+i0,z+j0;probes+=1
            if not H[j,i]and H[j+j0,i+i0]:oldsafe+=1
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            if not any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)):
                if not H[j,i]and not H[j+j0,i+i0]and (x,y,z)in d0 and not any((xx,q,zz)in old for q in range(y-4,y+2)):oldhaz.append(((x,y,z),i0,j0))
                else:raise ValueError('actual new slump or old/new unsupported fall')
    floor={p for p in b if 0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0]and F0[p[2]-Z,p[0]-X]and p[1]==int(T2[p[2]-Z,p[0]-X])+1}
    need(not high and len(oldhaz)==7 and len(floor)==10331 and floor<=e.keys()and probes==85000,'actual connected floor/high/hazard census differs')
    links=[]
    for p in b:
        if p not in a0:continue
        for q in b[p]:
            i,j=q[0]-X,q[2]-Z
            if 0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i]:links.append((p,q))
    oldends={p for p,q in links};need(len(links)==15 and len(oldends)==13,'actual deliberate gate contact count differs')
    for p in oldends:
        x0,x1=distances(a0,p),distances(b,p);need(all(x0.get(q)==x1.get(q)for q in oldends),'actual old gate path shortcut')
    return {'actualPriorHistoricalLocalReachableDistancesExact':len(d0),'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorOldBoundaryReachable':len(oldB),'actualAllEligibleInteriorFloorConnected':len(floor),'actualInteriorFloorDisconnected':0,'actualOldGateOrderedDistancesExact':len(oldends)**2,'actualAllOldNewVoidFacingProbesSafe':oldsafe,'actualNewlyReachableHighStances':0,'actualStrictD8Probes':probes,'actualNewOrOldNewUnsafeFalls':0,'actualInheritedOldToOldUnsafeUnchanged':sorted(oldhaz),'actualIndividualRootedSpruceProofs':proofs}
def build(old,parent,v1,prior,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,v1,prior,surface))==(OLD,V7,V1,V2,SURFACE),'wrong exact glacial slump ancestor')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,guard)
    with ZipFile(v1)as a:r1=wide(a,*C,R)
    _,delta,bt,trees,tree_geometry,oldtrees=aprons(r1,H,F0,B,T,wall,lo,X,Z,extra);T2=T.copy()
    for(x,z),v in delta.items():T2[z-Z,x-X]+=v
    with ZipFile(parent)as a,ZipFile(prior)as b:hist=wide(a,*C,R);r=wide(b,*C,R)
    n,shape,wallmat,newroots,newtree,oldt,iso=sculpt(r,H,F0,B,T2,wall,lo,X,Z,extra,trees,tree_geometry)
    edits={p:n.get(p)for p in r.keys()|n.keys()if r.get(p)!=n.get(p)};added=n.keys()-r.keys();removed=r.keys()-n.keys()
    need((len(added),len(removed),len(edits)-len(added)-len(removed),len(shape),len(iso))==(3644,484,2868,308,34)and removed<=oldt and not edits.keys()&hist.keys()and all(p[::2]not in guard and H[p[2]-Z,p[0]-X]for p in edits),'old/protected raw state changed')
    seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in n and(p[0]+i,p[1]+j,p[2]+k)not in added for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual new ice slump/tree detached')
    proof=review(hist,r,n,H,F0,B,T2,X,Z,newroots,newtree);by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    results={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong exact prior region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);before=parse_chunk(payload(op[idx]),cx,cz,**opts);after=dict(before)
                for q,v in ed.items():
                    if v is None:need(q in after,'prior new tree state absent');del after[q]
                    else:after[q]=v['Name']
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb.get(q)==v for q,v in ed.items()),'actual native slump delta differs')
                count['added']+=len(bb.keys()-src.keys());count['removed']+=len(src.keys()-bb.keys());count['materialChanges']+=len(ed)-len(bb.keys()-src.keys())-len(src.keys()-bb.keys())
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet differed')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,name,rr);results[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        need(sum(v['added']for v in results.values())==3644 and sum(v['removed']for v in results.values())==484 and sum(v['materialChanges']for v in results.values())==2868,'actual encoded addition/removal census differs')
        meta['dry_blocks']+=len(added)-len(removed);record={'schema':'origins/frostpine-kettle-actual-wall-slumps/1','base':V2,'actualAddedRootedNativeVoxels':len(added),'actualRemovedOnlyFormerNewSpruceVoxels':len(removed),'actualMaterialOnlyChanges':len(edits)-len(added)-len(removed),'actualNativeBroadSlumpColumns':len(shape),'actualClosedInaccessibleFloorPockets':len(iso),'actualHistoricalStatesUnchanged':True,'actualProtectedColumnsUntouched':True,'regions':results,**proof,'runtimeActivation':False,'visualApproval':False}
        meta['composition']['frostpineKettleWallSlumps']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual rooted moraine wall slumps and sparse ice lenses.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and review(hist,r,after,H,F0,B,T2,X,Z,newroots,newtree)==proof,'actual post-encoded slump geometry/topology differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
