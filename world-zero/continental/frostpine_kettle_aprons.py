"""Broad rooted glacial forefoot aprons and connected spruce silhouettes."""
from frostpine_kettle_cirque import *
V1='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
def sculpt(r,H,F0,B,T,wall,lo,X,Z,extra):
    oldtrees={p for p,m in extra.items()if m in ('minecraft:spruce_log','minecraft:spruce_leaves')};n={p:v for p,v in r.items()if p not in oldtrees};rest={p for p in extra if p not in oldtrees}
    delta={};paint={};buttress={};trees=[];tree_geometries=[]
    def top(x,z):return int(T[z-Z,x-X])
    def avail(x,z):
     i,j=x-X,z-Z
     return 0<=i<H.shape[1]and 0<=j<H.shape[0]and F0[j,i]and not any((x,q,z)in rest for q in range(top(x,z)+1,top(x,z)+15))
    # Long asymmetric talus slope aprons from sidewalls. Width varies by
    # hand-authored row knots, broad valley trunk remains open.
    west=[(-711,5),(-704,10),(-695,17),(-685,21),(-674,18),(-664,13),(-655,16),(-646,8),(-640,3)]
    east=[(-713,4),(-706,9),(-698,18),(-687,21),(-675,17),(-665,22),(-654,16),(-646,9),(-640,3)]
    def interp(z,knots):
     for (a,b),(c,d)in zip(knots,knots[1:]):
      if a<=z<=c:return round(b+(d-b)*(z-a)/(c-a))
     return 0
    for z in range(-713,-639):
     j=z-Z;xs=np.nonzero(H[j])[0]
     if not len(xs):continue
     left,right=int(xs.min()+X),int(xs.max()+X)
     for side,edge,width in ((1,left,interp(z,west)),(-1,right,interp(z,east))):
      if not width:continue
      for k in range(2,width+1):
       x=edge+side*k
       if not avail(x,z):continue
       # actual wide accessible foothill slope, 1 step every ~2 columns.
       q=max(0,min(12,(width-k+1)//2))
       if q:delta[x,z]=q;paint[x,z]='andesite'if q>7 else'tuff'if q>3 else'snow_block'
    # Relax the proposed lower apron heights toward prior native face grade
    # until all exposed floor neighbors differ at most 2 (prefer broad access).
    for sweep in range(12):
     ch=0
     for p in sorted(delta):
      x,z=p
      for i,j in D8:
       q=x+i,z+j
       if not avail(*q):continue
       a=top(*p)+delta.get(p,0);b=top(*q)+delta.get(q,0)
       if a>b+2 and delta.get(p,0)>0:
        v=min(delta[p],a-b-2);delta[p]-=v;ch+=v
     if not ch:break
    # Grounded high rim buttresses, naturally taper into raised apron but
    # offer no new climbable high ridge. Broad continuous face shoulders.
    for z,a0,b0 in [(-703,3,7),(-702,3,8),(-701,3,9),(-700,3,10),(-699,3,10),(-698,3,10),(-697,3,9),(-696,3,8),(-695,3,7),
                     (-676,3,7),(-675,3,9),(-674,3,10),(-673,3,11),(-672,3,11),(-671,3,10),(-670,3,9),(-669,3,7)]:
     xs=np.nonzero(H[z-Z])[0];left,right=int(xs.min()+X),int(xs.max()+X)
     # north group on western wall, south group eastern wall.
     for k in range(a0,b0+1):
      x=(left+k)if z<-690 else(right-k)
      if not avail(x,z):continue
      Y=top(x,z)+delta.get((x,z),0);height=5+min(6,max(0,b0-k))
      # Upper backwall remains unreachable and physically tied to apron/bed.
      for q in range(1,height+1):buttress[x,Y+q,z]='minecraft:andesite'if q<=2 else'minecraft:tuff'if q<=4 else'minecraft:calcite'if q<=5 else'minecraft:andesite'
    # Twelve exact dry pockets behind the tall sidewall buttresses were
    # inaccessible in the first full raw prototype. Close these with
    # rooted continuation of the actual moraine face, not phantom floor.
    for x,z in [(-1723,-702),(-1723,-701),(-1723,-700),(-1722,-699),(-1722,-698),(-1722,-697),(-1620,-676),(-1619,-675),(-1619,-674),(-1619,-673),(-1618,-672),(-1618,-671)]:
     Y=top(x,z)+delta.get((x,z),0)
     for q in range(1,6):buttress[x,Y+q,z]='minecraft:andesite'if q<=3 else'minecraft:tuff'if q==4 else'minecraft:calcite'
    # Apply broad rooted apron and strata. Layered cliff colors vary gently
    # with absolute height and longitudinal geography instead of stripes.
    for(x,z),v in delta.items():
     if v<=0:continue
     Y=top(x,z)
     for y in range(Y+1,Y+v+1):n[x,y,z]={'Name':'minecraft:tuff'if y<=Y+2 else 'minecraft:andesite'if y<Y+v else'minecraft:snow_block'}
     n[x,Y+v,z]={'Name':'minecraft:'+paint[x,z]}
    # Color actual old new-only moraine side wall inward face with lateral
    # gently tilted layers; no raw historical cells or top cap altered.
    for j,i in np.argwhere(B):
     x,z=int(i+X),int(j+Z)
     if not any(F0[j+b,i+a]for a,b in D8):continue
     Y=int(wall[j,i])
     for y in range(int(lo[j,i]),Y):
      if not any((x+a,y,z+b)not in r for a,b in D4 if F0[j+b,i+a]):continue
      band=y-(z+690)//8
      if band<86:m='tuff'
      elif band<92:m='andesite'
      elif band<96:m='calcite'
      elif band<102:m='andesite'
      elif band<106:m='packed_ice'
      elif band<113:m='tuff'
      elif band<118:m='calcite'
      else:m='andesite'
      n[x,y,z]={'Name':'minecraft:'+m}
    for p,v in buttress.items():
     assert p not in n,p
     n[p]={'Name':v}
    # Per-tree connected branch/log silhouettes, each proven by its own
    # six-face traversal rather than relying on a shared world connected set.
    def tree(x,z,ht,veer):
     Y=top(x,z)+delta.get((x,z),0);b={}
     if not avail(x,z) or any((x,q,z)in n for q in range(Y+1,Y+ht+2)):return
     for k in range(1,ht+1):b[x,Y+k,z]='minecraft:spruce_log'
     # Asymmetric actual branch support logs at three heights, two sides.
     for h,dx,dz in [(ht-5,veer,0),(ht-3,-veer,0),(ht-2,0,1)]:
      b[x+dx,Y+h,z+dz]='minecraft:spruce_log'
      b[x+2*dx,Y+h,z+2*dz]='minecraft:spruce_log'
     # Connected solid branch clusters with tapered tiers and irregular arms.
     tiers=[(ht-6,2,veer,0),(ht-5,3,veer,0),(ht-4,3,0,0),(ht-3,2,-veer,0),(ht-2,2,0,1),(ht-1,1,0,0),(ht,1,0,0),(ht+1,0,0,0)]
     for h,R0,dx,dz in tiers:
      for i in range(-R0,R0+1):
       for j in range(-R0,R0+1):
        if(abs(i)+abs(j)>R0+1)or (abs(i)==R0 and abs(j)==R0 and R0>1):continue
        p=x+i+dx,Y+h,z+j+dz;b.setdefault(p,'minecraft:spruce_leaves')
     if any(p in n or not F0[p[2]-Z,p[0]-X]for p in b):return
     root=(x,Y+1,z);seen={root};queue=deque([root])
     while queue:
      xx,yy,zz=queue.popleft()
      for i,j,k in D6:
       p=xx+i,yy+j,zz+k
       if p in b and p not in seen:seen.add(p);queue.append(p)
     need(seen==b.keys(),'individual spruce leaf/log geometry is detached')
     n.update({p:state_cirque(v)for p,v in b.items()});trees.append((x,Y,z,ht,len(b)));tree_geometries.append({p:state_cirque(v)for p,v in b.items()})
    for x,z,ht,dx in [(-1691,-675,11,1),(-1684,-681,12,-1),(-1699,-684,10,-1),(-1688,-692,11,1),(-1702,-694,12,-1),(-1674,-698,9,1),(-1667,-709,12,-1),(-1682,-717,10,-1),(-1669,-725,9,1),(-1688,-729,12,1),(-1698,-735,10,-1)]:tree(x,z,ht,dx)
    return n,delta,buttress,trees,tree_geometries,oldtrees
def proof(old,r,n,H,F0,B,T,X,Z,delta,trees,tree_geometries):
    a0=native_dry_graph(solids(old));a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d0,d,e=distances(a0,START),distances(a,START),distances(b,START)
    oldB={p for p in d0 if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d0),len(d),len(e),len(oldB))==(26447,37261,37110,588)and all(e.get(p)==v for p,v in d0.items())and oldB<=e.keys()and not(e.keys()&a0.keys()-d0.keys()),'actual old routes or old access changed')
    need(len(trees)==len(tree_geometries)==11,'actual hand spruce count differs')
    treereport=[]
    for root,v in zip(trees,tree_geometries):
        x,Y,z,ht,k=root;p=x,Y+1,z;seen={p};queue=deque([p])
        while queue:
            x0,y0,z0=queue.popleft()
            for i,j,m in D6:
                q=x0+i,y0+j,z0+m
                if q in v and q not in seen:seen.add(q);queue.append(q)
        need(seen==v.keys()and len(v)==k and all(n[q]==w for q,w in v.items()),'actual individual spruce detached or not encoded')
        treereport.append({'root':root,'actualPerTreeSixFaceConnectedVoxels':len(seen),'rawSha256':h(json.dumps([[q,n[q]]for q in sorted(v)],sort_keys=True).encode())})
    s=solids(n);oldhaz=[];probes=0;high=[];oldsafe=0
    for x,y,z in e:
        i,j=x-X,z-Z
        if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or not any(H[j+b0,i+a0]for a0,b0 in D8+((0,0),)):continue
        if H[j,i]and(B[j,i]or y>int(T[j,i])+delta.get((x,z),0)+1):high.append((x,y,z))
        for i0,j0 in D8:
            xx,zz=x+i0,z+j0;probes+=1
            if not H[j,i]and H[j+j0,i+i0]:oldsafe+=1
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            if not any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)):
                if not H[j,i]and not H[j+j0,i+i0]and (x,y,z)in d0 and not any((xx,q,zz)in old for q in range(y-4,y+2)):oldhaz.append(((x,y,z),i0,j0))
                else:raise ValueError('actual new apron or old/new unsupported fall')
    floor={p for p in b if 0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0]and F0[p[2]-Z,p[0]-X]and p[1]==int(T[p[2]-Z,p[0]-X])+delta.get(p[::2],0)+1}
    need(not high and len(oldhaz)==7 and len(floor)==10663 and floor<=e.keys()and probes==87656,'actual connected floor/old inherited hazard census differs')
    links=[]
    for p in b:
        if p not in a0:continue
        for q in b[p]:
            i,j=q[0]-X,q[2]-Z
            if 0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i]:links.append((p,q))
    oldends={p for p,q in links};need(len(links)==15 and len(oldends)==13,'actual gate contact count differs')
    for p in oldends:
        x0,x1=distances(a0,p),distances(b,p);need(all(x0.get(q)==x1.get(q)for q in oldends),'actual old gate path shortcut')
    return {'actualPriorHistoricalLocalReachableDistancesExact':len(d0),'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorOldBoundaryReachable':len(oldB),'actualAllEligibleInteriorFloorConnected':len(floor),'actualInteriorFloorDisconnected':0,'actualOldGateOrderedDistancesExact':len(oldends)**2,'actualAllOldNewVoidFacingProbesSafe':oldsafe,'actualNewlyReachableHighStances':0,'actualStrictD8Probes':probes,'actualNewOrOldNewUnsafeFalls':0,'actualInheritedOldToOldUnsafeUnchanged':sorted(oldhaz),'actualIndividualRootedSpruceProofs':treereport}
def build(old,parent,prior,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior,surface))==(OLD,V7,V1,SURFACE),'wrong exact kettle ancestry')
    g=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,g)
    with ZipFile(parent)as a,ZipFile(prior)as b:hist=wide(a,*C,R);r=wide(b,*C,R)
    n,delta,buttress,trees,tree_geometries,oldtrees=sculpt(r,H,F0,B,T,wall,lo,X,Z,extra)
    edits={p:n.get(p)for p in r.keys()|n.keys()if r.get(p)!=n.get(p)};added=n.keys()-r.keys();removed=r.keys()-n.keys()
    need((len(added),len(removed),len(edits)-len(added)-len(removed),sum(v>0 for v in delta.values()),len(buttress))==(9656,135,7927,1846,1005)and removed<=oldtrees and not edits.keys()&hist.keys()and all(p[::2]not in g and H[p[2]-Z,p[0]-X]for p in edits),'historical/guard/raw V1 shape touched')
    # Six-face support of all added terrain/architecture/foliage states;
    # no detached foliage in actual candidate (per-tree independently above).
    seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in n and(p[0]+i,p[1]+j,p[2]+k)not in added for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual added apron or tree voxels detached')
    review=proof(hist,r,n,H,F0,B,T,X,Z,delta,trees,tree_geometries);by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    results={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong prior native region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);before=parse_chunk(payload(op[idx]),cx,cz,**opts);after=dict(before)
                for q,v in ed.items():
                    if v is None:need(q in after,'prior newly authored tree cell missing');del after[q]
                    else:after[q]=v['Name']
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb.get(q)==v for q,v in ed.items()),'actual native apron/tree delta differs')
                count['added']+=len(bb.keys()-src.keys());count['removed']+=len(src.keys()-bb.keys());count['materialChanges']+=len(ed)-len(bb.keys()-src.keys())-len(src.keys()-bb.keys())
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet changed');rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,name,rr);results[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        need(sum(v['added']for v in results.values())==9656 and sum(v['removed']for v in results.values())==135 and sum(v['materialChanges']for v in results.values())==7927,'actual exact native delta census differs')
        meta['dry_blocks']+=len(added)-len(removed);record={'schema':'origins/frostpine-kettle-actual-glacial-aprons/1','base':V1,'actualAddedRootedNativeVoxels':len(seen),'actualRemovedOnlyFormerNewSpruceVoxels':len(removed),'actualMaterialOnlyChanges':len(edits)-len(added)-len(removed),'actualRaisedInteriorFloorColumns':sum(v>0 for v in delta.values()),'actualHighSideMoraineButtressVoxels':len(buttress),'actualHistoricalRawStatesUnchanged':True,'actualProtectedColumnsUntouched':True,'regions':results,**review,'nativeActivation':False,'visualApproval':False}
        meta['composition']['frostpineKettleGlacialAprons']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual native glacial side aprons and individually rooted spruce profiles.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and proof(hist,r,after,H,F0,B,T,X,Z,delta,trees,tree_geometries)==review,'actual post-encoded apron/tree raw topology differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
