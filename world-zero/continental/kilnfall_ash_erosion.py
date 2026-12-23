"""Kilnfall contiguous mineral strata and asymmetric erosion, OFF."""
from kilnfall_ash_basin import *
V4='a55ba20164135a1e794c397fe14fb7e04952eaf36d3801b6ba6b07837938b360'
C=(-1407,1877);R=54;START=(-1400,94,1854)
def sculpt(r,H,T,X,Z):
    n=dict(r);delta={};paint={};changed=set()
    def top(x,z):return int(T[z-Z,x-X])
    def avail(x,z):
     return H[z-Z,x-X]and not any((x,q,z)in r for q in range(top(x,z)+1,top(x,z)+15))
    def mat(x,z,m):
     if avail(x,z):paint[x,z]=m
    def grade(x,z,v,m):
     if avail(x,z):delta[x,z]=v;paint[x,z]=m
    # West slope connected apron, deliberately asymmetric row profile bridges
    # the visible lower rock face into terrain. Larger coherent basalt stratum.
    apron=[(1861,-1442,-1436),(1862,-1444,-1433),(1863,-1445,-1431),(1864,-1445,-1429),(1865,-1445,-1427),(1866,-1444,-1425),(1867,-1444,-1424),(1868,-1443,-1424),(1869,-1442,-1424),(1870,-1441,-1425),(1871,-1440,-1427),(1872,-1439,-1429),(1873,-1438,-1430),(1874,-1437,-1431),(1875,-1435,-1431),(1876,-1434,-1432)]
    for z,a,b in apron:
     for x in range(a,b+1):
      D0=min(x-a,b-x,z-1860,1877-z)
      grade(x,z,1 if D0<=1 else 2 if D0<=3 else 3,'blackstone'if D0>2 else 'smooth_basalt')
    # Secondary separated erosion scar cuts down into west ash apron, not
    # connected to any protected historical block. Taper 1-2 deep.
    cut=[(1880,-1432),(1884,-1430),(1888,-1428),(1892,-1429),(1896,-1426)]
    for (a,b),(c,d) in zip(cut,cut[1:]):
     for z in range(a,c+1):
      cx=round(b+(d-b)*(z-a)/(c-a))
      for i in range(-3,4):
       dep=2 if abs(i)==0 and 1883<=z<=1893 else 1 if abs(i)<=1 else 0
       grade(cx+i,z,-dep,'tuff'if abs(i)<=1 else'gray_terracotta')
    # Coherent field layering, not checkerboard: red oxidized seam is narrow
    # and diagonal, wide brown floor surrounding it and gray ash trunk/bank.
    trunk=[(1857,-1405,4),(1863,-1409,5),(1869,-1409,7),(1875,-1406,5),(1881,-1403,8),(1887,-1404,7),(1893,-1405,6),(1899,-1407,4)]
    for(a,b,w),(c,d,w2) in zip(trunk,trunk[1:]):
     for z in range(a,c+1):
      f=(z-a)/(c-a);cx=round(b+(d-b)*f);W=round(w+(w2-w)*f)
      for x in range(-1447,-1360):
       if not avail(x,z):continue
       Y=top(x,z);m=r.get((x,Y,z),{}).get('Name');dist=abs(x-cx)
       if dist<=W-2:
        # Cut a shallow irregular channel, retain original solid 20-layer core.
        dep=1 if dist<=2 and 1864<=z<=1893 else 0
        if dep:grade(x,z,-dep,'tuff')
        else:mat(x,z,'tuff')
       elif dist<=W+1:mat(x,z,'gray_terracotta')
       elif dist<=W+4:mat(x,z,'smooth_basalt')
       elif m in ('minecraft:red_terracotta','minecraft:terracotta','minecraft:brown_terracotta'):
        # Draw one narrow iron-red vein, contiguous across individual
        # rows. Remaining warm ash surface is a broad matte brown band.
        if x<cx:
          vein=-1426+round((z-1875)*.38)
          mat(x,z,'red_terracotta'if abs(x-vein)<=2 else 'terracotta'if abs(x-vein)<=5 else 'brown_terracotta')
        else:
          vein=-1377-round((z-1875)*.32)
          mat(x,z,'red_terracotta'if abs(x-vein)<=2 else 'terracotta'if abs(x-vein)<=5 else 'brown_terracotta')
    # Apply exact grade and material, no existing props or historical column.
    for(x,z),d in delta.items():
     Y=top(x,z);Q=Y+d
     if d<0:
      for y in range(Q+1,Y+1):n.pop((x,y,z))
     else:
      for y in range(Y+1,Q+1):n[x,y,z]={'Name':'minecraft:basalt'}
    for(x,z),m in paint.items():n[x,top(x,z)+delta.get((x,z),0),z]={'Name':'minecraft:'+m}
    changed=paint.keys()|delta.keys()
    return n,delta,paint,changed
def topology(r,n,delta,changed):
    a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d,e=distances(a,START),distances(b,START);B={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d),len(e),len(B),len(e.keys()-d.keys()),sum(v!=0 for v in delta.values()))==(11466,11466,428,408,408)and B<=e.keys(),'actual erosion local routes/boundaries differ')
    s=solids(n);affected={(x+i,z+j)for x,z in changed for i in(-1,0,1)for j in(-1,0,1)};probes=0
    for x,y,z in e:
        if(x,z)not in affected:continue
        for i,j in D8:
            probes+=1;xx,zz=x+i,z+j
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)),'actual new ash erosion unsupported drop')
    return {'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(B),'actualChangedGroundColumns':sum(v!=0 for v in delta.values()),'actualRemappedReachableFloorStances':len(e.keys()-d.keys()),'actualAffectedNativeD8Probes':probes,'actualUnsafeFalls':0}
def build(old,parent,prior,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior,surface))==(OLD,PARENT,V4,SURFACE),'wrong exact Kilnfall erosion ancestor or owner')
    guard=guard_data(guards,topo);H,T,O,ramp,X,Z,*_=kilnplan(old,surface,guard)
    with ZipFile(parent)as a,ZipFile(prior)as b:history=wide(a,*C,R);r=wide(b,*C,R)
    n,delta,paint,changed=sculpt(r,H,T,X,Z);edits={p:n.get(p)for p in r.keys()|n.keys()if r.get(p)!=n.get(p)};added=n.keys()-r.keys();removed=r.keys()-n.keys()
    need((len(added),len(removed),len(edits)-len(added)-len(removed))==(443,212,1177)and not edits.keys()&history.keys()and all(p[::2]not in guard and H[p[2]-Z,p[0]-X]and p[1]>=int(T[p[2]-Z,p[0]-X])-2 for p in edits),'historical/guard state edited or cut too deep')
    D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1));seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in n and(p[0]+i,p[1]+j,p[2]+k)not in added for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual detached talus or raised erosion section')
    proof=topology(r,n,delta,changed);by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    regions={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong prior native region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);need(all(set(v)=={'Name'}for v in src.values()),'unexpected property-bearing raw states in new-only terrain');after={q:v['Name']for q,v in src.items()}
                for q,v in ed.items():
                    if v is None:need(q in after,'missing new-only terrain cut cell');del after[q]
                    else:after[q]=v['Name']
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb.get(q)==v for q,v in ed.items()),'actual native erosion delta differs')
                count['added']+=len(bb.keys()-src.keys());count['removed']+=len(src.keys()-bb.keys());count['materialChanges']+=len(ed)-len(bb.keys()-src.keys())-len(src.keys()-bb.keys())
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet altered')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,name,rr);regions[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        need(sum(v['added']for v in regions.values())==443 and sum(v['removed']for v in regions.values())==212 and sum(v['materialChanges']for v in regions.values())==1177,'actual native erosion delta census differs')
        meta['dry_blocks']+=len(added)-len(removed);record={'schema':'origins/kilnfall-actual-contiguous-ash-strata-erosion/1','base':V4,'actualAddedRootedNativeBlocks':len(added),'actualRemovedOnlyFormerBasinTerrainBlocks':len(removed),'actualMaterialChanges':len(edits)-len(added)-len(removed),'actualAllHistoricalStatesUnchanged':True,'actualProtectedColumnsUntouched':True,'regions':regions,**proof,'runtimeActivation':False,'visualApproval':False}
        meta['composition']['kilnfallContiguousAshStrata']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native hand-authored contiguous mineral strata and shallow erosion.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and topology(r,after,delta,changed)==proof,'actual post-encoded erosion raw/topology differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
