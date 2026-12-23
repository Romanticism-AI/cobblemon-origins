"""Kilnfall hand-profiled basalt spurs and ash drainage treatment, OFF."""
from kilnfall_ash_basin import *
V3='c5eb2d54c5b88a6439b952f18555d540c541a3d32a437d883ec0e3f434f5e3da'
C=(-1407,1875);R=42;START=(-1400,94,1854)
def sculpt(r,H,T,X,Z):
    n=dict(r);changed=set();rock={};delta={}
    # dry ash drainage with one trunk and small lateral chute; actual
    # material strata follow irregular hand-drawn channel centerline.
    channel=[(1858,-1406),(1863,-1409),(1868,-1410),(1873,-1407),(1878,-1404),(1883,-1402),(1888,-1404),(1893,-1405)]
    def top(x,z):return int(T[z-Z,x-X])
    def paint(x,z,m):
     if not H[z-Z,x-X]or any((x,q,z)in r for q in range(top(x,z)+1,top(x,z)+5)):return
     n[x,top(x,z),z]={'Name':'minecraft:'+m};changed.add((x,z))
    for(a,b),(c,d)in zip(channel,channel[1:]):
     for z in range(a,c+1):
      cx=round(b+(d-b)*(z-a)/(c-a))
      for i in range(-4,5):
       paint(cx+i,z,'tuff'if abs(i)<=1 else 'gray_terracotta'if abs(i)<=2 else 'terracotta'if (z+i)%4 else 'smooth_basalt')
    # Weather broad orange toward iron-brown soil around native gate vista.
    # Irregular hand-selected row strips of matte ash/brown, matching gully.
    for z,a,b in [(1889,-1420,-1392),(1888,-1421,-1389),(1887,-1422,-1388),(1886,-1423,-1388),(1885,-1423,-1389),(1884,-1424,-1390),(1883,-1424,-1391),(1882,-1424,-1391),(1881,-1423,-1393),(1880,-1422,-1393),(1879,-1422,-1394),(1878,-1421,-1395),(1877,-1420,-1395),(1876,-1419,-1396),(1875,-1418,-1398)]:
     for x in range(a,b+1):
      if (x,z)in changed:continue
      Y=top(x,z);v=r.get((x,Y,z),{}).get('Name')
      if v=='minecraft:red_terracotta':paint(x,z,'terracotta'if (x+2*z)%5<3 else'brown_terracotta')
    # Grounded polygon basalt spurs, from profiles not scattered pillars.
    rows=[(1870,-1426,-1422),(1871,-1429,-1420),(1872,-1430,-1419),(1873,-1430,-1419),(1874,-1431,-1418),(1875,-1430,-1418),(1876,-1429,-1419),(1877,-1428,-1419),(1878,-1426,-1420),(1879,-1424,-1421)]
    rows2=[(1865,-1391,-1388),(1866,-1393,-1387),(1867,-1394,-1386),(1868,-1394,-1386),(1869,-1395,-1385),(1870,-1393,-1385),(1871,-1392,-1386),(1872,-1390,-1387)]
    for q,rs in enumerate((rows,rows2)):
     for z,a,b in rs:
      for x in range(a,b+1):
       if not H[z-Z,x-X]:continue
       Y=top(x,z);d=min(x-a,b-x,z-rs[0][0],rs[-1][0]-z);h=5+min(4,max(0,d))+(q==0 and (x+z)%3==0)
       if any((x,y,z)in r for y in range(Y+1,Y+h+1)):continue
       for y in range(Y+1,Y+h+1):
        m='blackstone'if y<=Y+2 else'basalt'if (x-z)%3 else'smooth_basalt'
        if y==Y+h and (x+z)%4==0:m='tuff'
        n[x,y,z]={'Name':'minecraft:'+m}
       rock[x,z]=h;changed.add((x,z))
    return n,changed,rock
def topology(r,n,changed,rock):
    a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d,e=distances(a,START),distances(b,START);B={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R};need((len(d),len(e),len(B),len(rock))==(7025,6872,328,153)and B<=e.keys()and e.keys()<=d.keys(),'actual fracture-rib route boundaries differ')
    s=solids(n);affected={(x+i,z+j)for x,z in changed for i in(-1,0,1)for j in(-1,0,1)};probes=0
    for x,y,z in e:
        if(x,z)not in affected:continue
        for i,j in D8:
            probes+=1;xx,zz=x+i,z+j
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)),'actual unsafe new basalt fracture relief')
    return {'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(B),'actualNewlyReachableStances':0,'actualAffectedNativeD8Probes':probes,'actualUnsafeFalls':0,'actualNativeRockSpurColumns':len(rock)}
def build(old,parent,prior,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior,surface))==(OLD,PARENT,V3,SURFACE),'wrong exact Kilnfall authority/successor')
    guard=guard_data(guards,topo);H,T,O,ramp,X,Z,*_=kilnplan(old,surface,guard)
    with ZipFile(parent)as a,ZipFile(prior)as b:history=wide(a,*C,R);r=wide(b,*C,R)
    n,changed,rock=sculpt(r,H,T,X,Z);edits={p:n[p]for p in n if n[p]!=r.get(p)};added=n.keys()-r.keys();need(r.keys()<=n.keys() and (len(added),len(edits)-len(added))==(1015,504)and not edits.keys()&history.keys() and all(p[::2]not in guard and H[p[2]-Z,p[0]-X]and p[1]>=int(T[p[2]-Z,p[0]-X])for p in edits),'old/protected/floor depth touched')
    # Every new spur voxel physically connected by six faces to retained basin terrain.
    D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1));seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in r for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual detached geological spur')
    proof=topology(r,n,changed,rock);by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    regions={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong exact prior region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);need(all(set(v)=={'Name'}for v in src.values()),'unexpected property-bearing native states in new-only region');after={q:v['Name']for q,v in src.items()};after.update({q:v['Name']for q,v in ed.items()})
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb[q]==v for q,v in ed.items())and src.keys()<=bb.keys(),'unverified native geology delta')
                count['added']+=len(bb.keys()-src.keys());count['materialChanges']+=len(ed)-len(bb.keys()-src.keys())
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet/header altered')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added'];zip_item(dst,name,rr);regions[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        need(sum(v['added']for v in regions.values())==1015 and sum(v['materialChanges']for v in regions.values())==504,'actual native change census differs')
        meta['dry_blocks']+=len(added);record={'schema':'origins/kilnfall-actual-fracture-ribs-ash-drainage/1','base':V3,'actualAddedRootedNativeBlocks':len(added),'actualMaterialOnlyChanges':len(edits)-len(added),'actualNoHistoricalStateChanged':True,'actualNoProtectedColumnChanged':True,'regions':regions,**proof,'runtimeActivation':False,'visualApproval':False}
        meta['composition']['kilnfallFractureRibs']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native hand-row ash gullies and basalt fracture ribs; no authority.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and topology(r,after,changed,rock)==proof,'actual encoded fracture raw/topology differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
