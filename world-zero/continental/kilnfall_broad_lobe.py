"""Kilnfall broad continuous volcanic lobe and deep erosion, OFF."""
from kilnfall_ash_basin import *
from kilnfall_ash_erosion import sculpt as erosion,C as EC,R as ER
V4='a55ba20164135a1e794c397fe14fb7e04952eaf36d3801b6ba6b07837938b360'
V5='41f5593a4fe146e934207d73844ddb5525378b156f54a610406b430e64547e8d'
ECO='82ca2eb74c55f4c60731e870665e1acb0898ce5ee17542c30c276957b7bf688c'
C=(-1405,1850);R=85;START=(-1400,94,1854)
def sculpt(r,H,T5,X,Z,eco):
    protected=set()
    for site in eco['actualSeparateHabitatCandidates']:
     for q in [site['actualBed'],site['actualObserver']]+[p for path in site['actualTwoDisjointLocalReciprocalWithdrawals']+site['actualOnwardGatePaths']for p in path]:
      x,y,z=q
      protected|={(x+i,z+j)for i in range(-2,3)for j in range(-2,3)}
    D0=distance_transform_edt(H);n=dict(r);delta={};paint={}
    def top(x,z):return int(T5[z-Z,x-X])
    def avail(x,z,grade=False):
     i,j=x-X,z-Z
     return 0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i]and (x,z)not in protected and (not grade or D0[j,i]>=7)and not any((x,q,z)in r for q in range(top(x,z)+1,top(x,z)+13))
    def col(x,z,m):
     if avail(x,z):paint[x,z]=m
    def grade(x,z,v,m):
     if avail(x,z,True):delta[x,z]=v;paint[x,z]=m
    # Three large actual visible red formations: replace scattered strong
    # red sheet by broad charcoal-brown strata and narrower iron-rich bands.
    for (x,y,z),v in r.items():
     if not(-1470<=x<=-1340 and 1785<=z<=1910)or not avail(x,z)or y!=top(x,z):continue
     if v['Name'] not in ('minecraft:red_terracotta','minecraft:terracotta','minecraft:brown_terracotta'):continue
     if z<=1854 and x>=-1405:
      seam=-1369+round((z-1828)*.36)+round(3*sin((z-1810)/13));d=x-seam
      m='red_terracotta'if abs(d)<=2 else 'terracotta'if abs(d)<=6 else 'brown_terracotta'if d>0 else 'gray_terracotta'
     elif z>=1878 and x<=-1405:
      seam=-1427+round((z-1892)*.45);d=x-seam
      m='red_terracotta'if abs(d)<=2 else 'terracotta'if abs(d)<=5 else 'brown_terracotta'if d<0 else 'gray_terracotta'
     elif z<=1820 and x<=-1441:
      seam=-1453+round((z-1802)*.2);d=x-seam
      m='red_terracotta'if abs(d)<=1 else 'terracotta'if abs(d)<=4 else 'brown_terracotta'
     else:continue
     col(x,z,m)
    # Asymmetric broad east sloping volcanic flow lobe, roughly 24x31.
    # The outer contour is irregular and connected to ridge, not separate
    # spikes. Dark basalt core, gray weathered edge, steepened interior crest.
    ridge=[(1818,-1370,-1363),(1819,-1374,-1360),(1820,-1378,-1358),(1821,-1379,-1357),(1822,-1380,-1355),(1823,-1381,-1354),(1824,-1381,-1353),(1825,-1380,-1352),(1826,-1381,-1352),(1827,-1380,-1352),(1828,-1380,-1351),(1829,-1379,-1351),(1830,-1379,-1350),(1831,-1378,-1350),(1832,-1377,-1350),(1833,-1376,-1350),(1834,-1375,-1350),(1835,-1375,-1350),(1836,-1374,-1351),(1837,-1373,-1351),(1838,-1372,-1352),(1839,-1371,-1354),(1840,-1370,-1355),(1841,-1369,-1356),(1842,-1368,-1357),(1843,-1367,-1358),(1844,-1366,-1360),(1845,-1365,-1361)]
    for z,a,b in ridge:
     for x in range(a,b+1):
      d=min(x-a,b-x,z-1817,1846-z)
      q=1 if d<=1 else 2 if d<=3 else 3 if d<=5 else 4 if d<=7 else 5
      grade(x,z,q,'smooth_basalt'if d<=1 else 'basalt'if d<=4 else 'blackstone')
    # Broad lower erosion tongue along east lobe's outer flank. Independent
    # of main gate and ecology lanes, cut 1-4 deep with wider shoulders.
    channel=[(1819,-1386),(1823,-1388),(1827,-1386),(1831,-1383),(1835,-1381),(1839,-1379),(1843,-1377),(1847,-1376),(1851,-1375)]
    for(a,b),(c,d)in zip(channel,channel[1:]):
     for z in range(a,c+1):
      x0=round(b+(d-b)*(z-a)/(c-a))
      for i in range(-6,7):
       dep=4 if abs(i)==0 and 1824<=z<=1845 else 3 if abs(i)<=1 else 2 if abs(i)<=3 else 1 if abs(i)<=4 else 0
       grade(x0+i,z,-dep,'tuff'if abs(i)<=2 else 'gray_terracotta'if abs(i)<=4 else 'brown_terracotta')
    # Additional west fracture apron as actual contiguous ground relief, not
    # random boulders. Deliberately avoids actual F063 footprint/withdrawals.
    west=[(1848,-1441,-1437),(1849,-1441,-1435),(1850,-1440,-1434),(1851,-1441,-1433),(1852,-1440,-1433),(1853,-1440,-1432),(1854,-1440,-1432),(1855,-1439,-1432),(1856,-1439,-1432),(1857,-1439,-1432),(1858,-1438,-1432),(1859,-1438,-1432),(1860,-1438,-1433)]
    for z,a,b in west:
     for x in range(a,b+1):
      d=min(x-a,b-x,z-1847,1861-z);q=1 if d<=1 else 2 if d<=2 else 3
      grade(x,z,q,'smooth_basalt'if d<=1 else 'blackstone')
    # Relax only proposed grade amplitudes toward the prior native surface;
    # never introduce edits into an unchanged/protected column. This breaks
    # dangerous cliff cuts while retaining broader asymmetrical ridge shape.
    native_caps={}
    for (x,y,z),v in r.items():native_caps[x,z]=max(y,native_caps.get((x,z),-999))
    def safety_top(x,z):
     Y=top(x,z);cap=native_caps.get((x,z),Y)
     return max(Y,cap) if cap<=Y+3 else Y
    for sweep in range(12):
     changed_count=0
     for x,z in sorted(delta):
      for i,j in D8:
       xx,zz=x+i,z+j
       if not(0<=xx-X<H.shape[1]and 0<=zz-Z<H.shape[0]and H[zz-Z,xx-X]):continue
       p=(x,z);q=(xx,zz);a=safety_top(*p)+delta.get(p,0);b=safety_top(*q)+delta.get(q,0)
       if a==b or abs(a-b)<=3:continue
       if b>a:p,q=q,p;a,b=b,a
       excess=a-b-3
       hp=max(0,delta.get(p,0));lp=max(0,-delta.get(q,0))
       if hp+lp==0:continue
       lo=min(lp,excess//2 if hp>0 else excess);hi=min(hp,excess-lo);lo=min(lp,excess-hi)
       if hi:delta[p]-=hi;changed_count+=hi
       if lo:delta[q]+=lo;changed_count+=lo
     if not changed_count:break
    # Apply erosion cut and coherent palette with distinct contiguous mineral
    # subsoil, not uniform red checkerboard.
    for(x,z),v in delta.items():
     Y=top(x,z);Q=Y+v
     if v<0:
      for y in range(Q+1,Y+1):n.pop((x,y,z))
     else:
      for y in range(Y+1,Q+1):n[x,y,z]={'Name':'minecraft:tuff'if y<Y+2 else'minecraft:basalt'}
    for(x,z),m in paint.items():n[x,top(x,z)+delta.get((x,z),0),z]={'Name':'minecraft:'+m}
    changed=paint.keys()|delta.keys()
    return n,delta,paint,changed,protected
def topology(r,n,delta,changed):
    a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d,e=distances(a,START),distances(b,START);B={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d),len(e),len(B),len(e.keys()-d.keys()),sum(v!=0 for v in delta.values()))==(28657,28657,676,817,817)and B<=e.keys(),'actual volcanic lobe shape/boundaries differ')
    s=solids(n);affected={(x+i,z+j)for x,z in changed for i in(-1,0,1)for j in(-1,0,1)};probes=0
    for x,y,z in e:
        if(x,z)not in affected:continue
        for i,j in D8:
            probes+=1;xx,zz=x+i,z+j
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)),'actual broad lobe exposed unsupported fall')
    return {'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(B),'actualChangedGroundColumns':sum(v!=0 for v in delta.values()),'actualRemappedReachableFloorStances':len(e.keys()-d.keys()),'actualAffectedNativeD8Probes':probes,'actualUnsafeFalls':0}
def build(old,parent,prior_erosion,prior,surface,guards,topo,ecology,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior_erosion,prior,surface,ecology))==(OLD,PARENT,V4,V5,SURFACE,ECO),'wrong exact ancestor/owner/physical prospect source')
    guard=guard_data(guards,topo);H,T,O,ramp,X,Z,*_=kilnplan(old,surface,guard)
    with ZipFile(prior_erosion)as a:pr=wide(a,*EC,ER)
    _,ed,_,_=erosion(pr,H,T,X,Z);T5=T.copy()
    for(x,z),v in ed.items():T5[z-Z,x-X]+=v
    with ZipFile(parent)as a,ZipFile(prior)as b:hist=wide(a,*C,R);r=wide(b,*C,R)
    n,delta,paint,changed,protected=sculpt(r,H,T5,X,Z,json.loads(ecology.read_bytes()));edits={p:n.get(p)for p in r.keys()|n.keys()if r.get(p)!=n.get(p)};added=n.keys()-r.keys();removed=r.keys()-n.keys()
    need((len(added),len(removed),len(edits)-len(added)-len(removed))==(1610,505,2138)and not edits.keys()&hist.keys()and all(p[::2]not in guard|protected and H[p[2]-Z,p[0]-X]and p[1]>=int(T5[p[2]-Z,p[0]-X])-4 for p in edits),'historical/protected/physical habitat footprint touched')
    D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1));seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in n and(p[0]+i,p[1]+j,p[2]+k)not in added for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual detached broad volcanic lobe')
    proof=topology(r,n,delta,changed);by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    regions={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong prior exact native region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);need(all(set(v)=={'Name'}for v in src.values()),'unexpected property-bearing raw state in new-only geology');after={q:v['Name']for q,v in src.items()}
                for q,v in ed.items():
                    if v is None:need(q in after,'new-only terrain cut cell missing');del after[q]
                    else:after[q]=v['Name']
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb.get(q)==v for q,v in ed.items()),'actual encoded volcanic lobe delta differs')
                count['added']+=len(bb.keys()-src.keys());count['removed']+=len(src.keys()-bb.keys());count['materialChanges']+=len(ed)-len(bb.keys()-src.keys())-len(src.keys()-bb.keys())
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet altered')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,name,rr);regions[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        need(sum(v['added']for v in regions.values())==1610 and sum(v['removed']for v in regions.values())==505 and sum(v['materialChanges']for v in regions.values())==2138,'wrong actual raw broad lobe delta')
        meta['dry_blocks']+=len(added)-len(removed);record={'schema':'origins/kilnfall-actual-broad-volcanic-lobe/1','base':V5,'actualAddedRootedNativeBlocks':len(added),'actualRemovedFormerBasinOnlyGroundBlocks':len(removed),'actualMaterialChanges':len(edits)-len(added)-len(removed),'actualAllHistoricalRawStatesUnchanged':True,'actualProtectedPhysicalProspectColumns':len(protected),'actualProtectedColumnsUntouched':True,'regions':regions,**proof,'runtimeActivation':False,'visualApproval':False}
        meta['composition']['kilnfallBroadLobe']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF broad hand-profiled native volcanic lobe and erosion.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and topology(r,after,delta,changed)==proof,'actual encoded broad lobe topology/raw differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior_erosion','prior','surface','guards','topo','ecology','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
