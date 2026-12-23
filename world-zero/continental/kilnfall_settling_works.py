"""Hand-authored coherent Kilnfall settling ruin successor; OFF."""
from kilnfall_ash_basin import *
V1='09aadb011aa5f92e9399a75eaa9b65c75854cf90f9297440cc3ad6becd940add'
C=(-1400,1840);R=33;VIEW=(-1400,94,1854)
def sculpt(r,H,T,X,Z):
    def top(x,z):return int(T[z-Z,x-X])
    oldart={p for p in r if -1410<=p[0]<=-1388 and 1832<=p[2]<=1848 and p[1]>top(p[0],p[2])};need(len(oldart)==170,'wrong prior settling works native scope')
    new={p:v for p,v in r.items()if p not in oldart};art={}
    def put(x,y,z,m):
     need(H[z-Z,x-X]and y>top(x,z)and (x,y,z)not in new,'new architecture collided with retained floor')
     art[x,y,z]={'Name':'minecraft:'+m}
    def col(x,z,topY,brick='polished_blackstone_bricks'):
     Y=top(x,z)
     for y in range(Y+1,topY+1):
      m='blackstone'if y==Y+1 else 'polished_blackstone'if y==Y+2 else brick if y<topY else 'cracked_polished_blackstone_bricks'
      put(x,y,z,m)
    # long coherent rear wall with central sluice throat and deliberately
    # eroded end silhouettes, not separate generic piers.
    for x,h0 in [(-1410,1),(-1409,5),(-1408,5),(-1407,6),(-1406,6),(-1405,7),(-1404,8),(-1403,8),(-1397,8),(-1396,8),(-1395,7),(-1394,6),(-1393,6),(-1392,5),(-1391,5),(-1390,1)]:
     for z in (1834,1835):col(x,z,top(x,z)+h0)
    # central aperture spans five wide under a stepped stone arch. Rooted to
    # adjacent tall piers; overhead y100+, clear floor around y94.
    for z in (1834,1835):
     for x,lo,hi in [(-1403,99,102),(-1402,100,103),(-1401,101,104),(-1400,102,104),(-1399,101,104),(-1398,100,103),(-1397,99,102)]:
      for q in range(lo,hi+1):put(x,q,z,'polished_blackstone_bricks'if q<hi else'polished_blackstone')
    # east and western containment shoulders, visibly connected to rear and
    # tapering toward a large open south mouth. Existing floor unaffected.
    for z,q in [(1836,6),(1837,6),(1838,6),(1839,5),(1840,5),(1841,5),(1842,5),(1843,5),(1844,1),(1845,1)]:
     for x in (-1393,-1392):col(x,z,top(x,z)+q)
    for z,q in [(1836,6),(1837,6),(1838,5),(1839,5),(1840,5),(1841,1),(1842,1)]:
     for x in (-1408,-1407):col(x,z,top(x,z)+q)
    # buttress roots flank outer east wall, not unsupported roof props.
    for x,z,q in [(-1391,1837,3),(-1391,1838,3),(-1390,1838,2),(-1391,1840,2),(-1409,1836,2),(-1410,1836,1)]:col(x,z,top(x,z)+q)
    # Vertical oxidized and exposed copper contact strips in actual visible
    # front faces of the central sluice; they root on existing columns below.
    for x,z in ((-1403,1835),(-1397,1835)):
     for y in (97,98,99):
      if (x,y,z)in art:art[x,y,z]={'Name':'minecraft:cut_copper'if y==99 else'minecraft:oxidized_cut_copper'}
    # Raised iron/copper latch remnants on rear beam faces, rooted to arch.
    for x,y,z,m in [(-1402,101,1836,'oxidized_cut_copper'),(-1401,102,1836,'cut_copper'),(-1400,103,1836,'cut_copper'),(-1399,102,1836,'cut_copper'),(-1398,101,1836,'oxidized_cut_copper')]:put(x,y,z,m)
    new.update(art)
    return new,oldart,art

def review(r,new,oldart,art,H,T,X,Z):
    oldg=native_dry_graph(solids(r));g=native_dry_graph(solids(new));d=distances(oldg,VIEW);e=distances(g,VIEW)
    B={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d),len(e),len(B))==(4451,4421,264)and B<=e.keys(),'actual settling floor/old local boundaries differ')
    s=solids(new);changed={p[::2]for p in oldart|art.keys()};affected={(x+i,z+j)for x,z in changed for i in(-1,0,1)for j in(-1,0,1)};probes=0;high=[]
    for x,y,z in e:
        if(x,z)not in affected:continue
        if y>int(T[z-Z,x-X])+1:high.append((x,y,z))
        for i,j in D8:
            probes+=1;xx,zz=x+i,z+j
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)),'actual accessible new settling works unsafe')
    # All native new arch/roof cells physically rooted through six faces.
    D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1));roots={p for p in art if (p[0],p[1]-1,p[2])in new and(p[0],p[1]-1,p[2])not in art};seen=set(roots);queue=deque(roots)
    while queue:
        x,y,z=queue.popleft()
        for a,b,c in D6:
            p=x+a,y+b,z+c
            if p in art and p not in seen:seen.add(p);queue.append(p)
    need(seen==art.keys(),'actual detached settling works arch')
    need(all((x,y,z)not in s for x in range(-1402,-1397)for z in (1834,1835)for y in range(int(T[z-Z,x-X])+1,int(T[z-Z,x-X])+4)),'actual five-wide sluice passage obstructed')
    return {'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(B),'actualAffectedD8Probes':probes,'actualUnsafeFalls':0,'actualAboveFloorReachableStances':len(high),'actualAllArchitectureVoxelsRooted':len(seen),'actualOpenFiveWideSluicePassage':True}
def build(old,parent,prior,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior,surface))==(OLD,PARENT,V1,SURFACE),'wrong exact old/parent/prior geometry')
    guard=guard_data(guards,topo);H,T,O,ramp,X,Z,*_=kilnplan(old,surface,guard)
    with ZipFile(parent)as a,ZipFile(prior)as b:history=wide(a,*C,R);r=wide(b,*C,R)
    new,oldart,art=sculpt(r,H,T,X,Z);edits={p:new.get(p)for p in r.keys()|new.keys()if r.get(p)!=new.get(p)};added=new.keys()-r.keys();removed=r.keys()-new.keys()
    need((len(added),len(removed),len(edits)-len(added)-len(removed),len(art))==(316,92,52,394)and not edits.keys()&history.keys()and all(p[::2]not in guard and p[1]>int(T[p[2]-Z,p[0]-X])for p in edits),'history or protected floor altered')
    result=review(r,new,oldart,art,H,T,X,Z);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    proof={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n);need(h(orig)==rows[n]['sha256'],'wrong prior region')
            if n not in by:zip_item(dst,n,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
            for idx,ed in by[n].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                # Exact new Kilnfall-only architecture packets have no
                # historical property-bearing cells. Native raw decoding
                # and strict equality below protect every retained state;
                # do not broaden shared offline_anvil's opt-in allowlist.
                src=raw_states(op[idx]);need(all(set(v)=={'Name'}for v in src.values()),'unexpected property-bearing native state in new-only art packets');after={q:v['Name']for q,v in src.items()}
                for q,v in ed.items():
                    if v is None:need(q in after,'former actual art missing');del after[q]
                    else:after[q]=v['Name']
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need({q for q in src.keys()|bb.keys()if src.get(q)!=bb.get(q)}==ed.keys()and all(bb.get(q)==v for q,v in ed.items()),'actual native edit delta differs');count['added']+=len(bb.keys()-src.keys());count['removed']+=len(src.keys()-bb.keys());count['recolored']+=len(ed)-len(bb.keys()-src.keys())-len(src.keys()-bb.keys())
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[n]),'unrelated packet altered')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,n,rr);proof[n]={'changedPackets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        meta['dry_blocks']+=len(added)-len(removed);record={'schema':'origins/kilnfall-actual-settling-works-architecture/1','base':V1,'actualAddedNativeBlocks':len(added),'actualRemovedOnlyFormerV1ArchitectureBlocks':len(removed),'actualMaterialChanges':len(edits)-len(added)-len(removed),'actualArchitectureFinalVoxels':len(art),'actualHistoricalAndGroundStatesUnchanged':True,'regions':proof,**result,'runtimeActivated':False,'visualApproval':False}
        meta['composition']['kilnfallSettlingWorksV2']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF hand-authored coherent native ash settling works; no paid or spawn authority.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==new and review(r,after,oldart,art,H,T,X,Z)==result,'actual encoded art raw/topology differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
