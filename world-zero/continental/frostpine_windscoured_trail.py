"""Frostpine Kettle wind-scoured trail and clustered spruce, OFF."""
from frostpine_kettle_cirque import *
from frostpine_kettle_aprons import sculpt as aprons
from frostpine_kettle_slumps import sculpt as slumps
from verify_fulgar_turtwig_independent_bank import path
V1='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
V2='f00337ede9d3fc3a88fc22a3a556fbfec15f86f414b5267a7493f237fe2c5dd1'
V3='5832be2ec53f3526b9c772e4a966ad491626137d0f4ff7d3f8d6980e8317d917'
V4='b0ced0244dd19a85f66596243e2ded90bb7ccc403643b0e14695ed257830bf90'
def sculpt(r,H,F0,B,T2,X,Z,newroots,newtree):
    n=dict(r);original_tree={p for v in newtree for p in v}
    for p in original_tree:n.pop(p)
    def floor(x,z):return int(T2[z-Z,x-X])
    # Two genuine forest clusters, removing lone rear crown above the erratic.
    move={(-1688,-729):(-1700,-675),(-1674,-698):(-1665,-697)}
    rootrecords=[];treeproof=[]
    for root,v in zip(newroots,newtree):
     x,Y,z,ht,k=root;xx,zz=move.get((x,z),(x,z));yy=floor(xx,zz)
     shape={(a+xx-x,b+yy-Y,c+zz-z):s for(a,b,c),s in v.items()}
     need(not any(p in n or not F0[p[2]-Z,p[0]-X]or p[1]<=floor(p[0],p[2])for p in shape),'actual grove collision')
     n.update(shape);rootrecords.append((xx,yy,zz,ht,len(shape)));treeproof.append(shape)
    need(len(rootrecords)==11,'wrong actual grove root census')
    # Actual meandering navigable trail follows deliberate waypoints,
    # rather than height contour bands or a painted unreachable line.
    g=native_dry_graph(solids(n));d=distances(g,START)
    way=[START,(-1671,96,-634),(-1675,85,-645),(-1680,85,-657),(-1680,85,-668),(-1678,86,-678),(-1680,88,-690),(-1688,90,-699),(-1694,93,-708),(-1697,96,-719)]
    track=[]
    for a,b in zip(way,way[1:]):
     need(a in d and b in d,'actual track waypoint inaccessible')
     p=path(g,a,b,set());need(bool(p),'actual track segment unreachable')
     track.extend(p[:-1])
    track.append(way[-1]);trackxy={p[::2]for p in track}
    protected_track={(x+i,z+j)for x,z in trackxy for i in(-2,-1,0,1,2)for j in(-2,-1,0,1,2)}
    treecols={(p[0]+i,p[2]+j)for v in treeproof for p in v for i in(-1,0,1)for j in(-1,0,1)}
    delta={};paint={}
    def avail(x,z):
     i,j=x-X,z-Z
     return 0<=i<H.shape[1]and 0<=j<H.shape[0]and F0[j,i]and (x,z)not in treecols and not any((x,y,z)in n for y in range(floor(x,z)+1,floor(x,z)+16))
    def col(x,z,m):
     if avail(x,z):paint[x,z]=m
    def grade(x,z,q,m):
     if avail(x,z)and(x,z)not in protected_track:delta[x,z]=q;paint[x,z]=m
    # Asymmetric wind-scoured exposed stone sheets.
    for rows in [[(-647,-1694,-1685),(-648,-1696,-1684),(-649,-1697,-1683),(-650,-1698,-1682),(-651,-1698,-1681),(-652,-1697,-1680),(-653,-1696,-1679),(-654,-1696,-1680),(-655,-1694,-1681),(-656,-1692,-1683)],
                 [(-665,-1659,-1650),(-666,-1661,-1648),(-667,-1663,-1648),(-668,-1662,-1647),(-669,-1663,-1646),(-670,-1662,-1646),(-671,-1661,-1645),(-672,-1660,-1646),(-673,-1660,-1646),(-674,-1659,-1647),(-675,-1658,-1648),(-676,-1656,-1649),(-677,-1655,-1650)],
                 [(-699,-1688,-1682),(-700,-1690,-1680),(-701,-1691,-1679),(-702,-1691,-1678),(-703,-1692,-1678),(-704,-1693,-1677),(-705,-1693,-1677),(-706,-1693,-1678),(-707,-1692,-1679),(-708,-1691,-1680),(-709,-1689,-1682)]]:
     for z,a,b in rows:
      for x in range(a,b+1):
       depth=min(x-a,b-x,z-rows[0][0],rows[-1][0]-z)
       col(x,z,'andesite'if depth>1 else'tuff')
    # Four broad asymmetric snow drifts with actual low rise and
    # wind-scoured leeward edge; avoid protected track and tree volumes.
    for rows in [[(-650,-1702,-1696),(-651,-1704,-1695),(-652,-1705,-1694),(-653,-1706,-1693),(-654,-1707,-1693),(-655,-1706,-1693),(-656,-1706,-1694),(-657,-1705,-1694),(-658,-1704,-1695),(-659,-1703,-1696),(-660,-1701,-1697)],
                 [(-646,-1665,-1657),(-647,-1666,-1655),(-648,-1667,-1654),(-649,-1667,-1653),(-650,-1668,-1653),(-651,-1668,-1652),(-652,-1667,-1652),(-653,-1666,-1652),(-654,-1665,-1653),(-655,-1663,-1654),(-656,-1661,-1655)],
                 [(-686,-1696,-1690),(-687,-1698,-1689),(-688,-1699,-1688),(-689,-1699,-1687),(-690,-1698,-1687),(-691,-1698,-1686),(-692,-1698,-1686),(-693,-1697,-1687),(-694,-1696,-1688),(-695,-1695,-1690)],
                 [(-709,-1668,-1662),(-710,-1669,-1660),(-711,-1670,-1659),(-712,-1670,-1658),(-713,-1669,-1657),(-714,-1668,-1656),(-715,-1667,-1656),(-716,-1667,-1657),(-717,-1667,-1658),(-718,-1666,-1659),(-719,-1664,-1661)]]:
     for z,a,b in rows:
      for x in range(a,b+1):
       D0=min(x-a,b-x,z-rows[0][0],rows[-1][0]-z)
       q=1 if D0<=1 else 2
       grade(x,z,q,'snow_block')
    # Meandering compacted center and contiguous tuff shoulders. No random
    # per-block speckles: exact distance to actual route decides material.
    near={}
    for x,z in trackxy:
     for i in range(-2,3):
      for j in range(-2,3):
       if abs(i)+abs(j)<=3:near[x+i,z+j]=min(near.get((x+i,z+j),99),abs(i)+abs(j))
    for(x,z),q in near.items():
     if avail(x,z):paint[x,z]='andesite'if q<=1 else'tuff'
    # Snow drifts are softened only toward their prior ground; keep true
    # foot/head interval safe rather than introducing abrupt artificial step.
    for sweep in range(8):
     ch=0
     for x,z in sorted(delta):
      for i,j in D8:
       xx,zz=x+i,z+j
       if not avail(xx,zz):continue
       a=floor(x,z)+delta.get((x,z),0);b=floor(xx,zz)+delta.get((xx,zz),0)
       if a>b+2 and delta[x,z]>0:
        v=min(delta[x,z],a-b-2);delta[x,z]-=v;ch+=v
     if not ch:break
    for(x,z),v in delta.items():
     Y=floor(x,z)
     for y in range(Y+1,Y+v+1):n[x,y,z]={'Name':'minecraft:snow_block'}
    for(x,z),m in paint.items():n[x,floor(x,z)+delta.get((x,z),0),z]={'Name':'minecraft:'+m}
    return n,delta,paint,rootrecords,treeproof,original_tree,track
def review(hist,r,n,H,F0,B,T2,X,Z,delta,paint,roots,treeproof,original_tree,track):
    a0=native_dry_graph(solids(hist));a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d0,d,e=distances(a0,START),distances(a,START),distances(b,START)
    boundaries={p for p in d0 if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d0),len(d),len(e),len(boundaries))==(26447,36778,36781,588)and all(e.get(p)==v for p,v in d0.items())and boundaries<=e.keys()and not(e.keys()&a0.keys()-d0.keys()),'actual historical dry routes changed')
    need(len(track)==117 and all(p in e for p in track)and all(q in b[p]and p in b[q]for p,q in zip(track,track[1:])),'actual trail not reciprocally walkable')
    centers={p for p in track if 0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0]and F0[p[2]-Z,p[0]-X]}
    need(len(centers)==115 and all(n.get((x,y-1,z),{}).get('Name')in('minecraft:andesite','minecraft:tuff')for x,y,z in centers),'actual compacted trail center dark native support interrupted')
    reports=[]
    for root,v in zip(roots,treeproof):
        x,y,z,ht,k=root;seen={(x,y+1,z)};queue=deque(seen)
        while queue:
            xx,yy,zz=queue.popleft()
            for i,j,m in D6:
                p=xx+i,yy+j,zz+m
                if p in v and p not in seen:seen.add(p);queue.append(p)
        need(seen==v.keys() and len(seen)==k and all(n[p]==s for p,s in v.items()),'actual individual clustered spruce foliage detached')
        reports.append({'root':root,'actualIndividuallySixFaceConnected':len(seen),'actualRawSha256':h(json.dumps([[p,n[p]]for p in sorted(v)],sort_keys=True).encode())})
    s=solids(n);affected={(x+i,z+j)for x,z in paint.keys()|delta.keys()|{p[::2]for p in original_tree}|{p[::2]for v in treeproof for p in v}for i in(-1,0,1)for j in(-1,0,1)}
    probes=0;high=[];oldunsafe=[];whole=0
    for x,y,z in e:
        i,j=x-X,z-Z
        if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or not any(H[j+b0,i+a0]for a0,b0 in D8+((0,0),)):continue
        if H[j,i]and(B[j,i]or y>int(T2[j,i])+delta.get((x,z),0)+1):high.append((x,y,z))
        for a0,b0 in D8:
            xx,zz=x+a0,z+b0;whole+=1
            if H[j,i]and(x,z)in affected:probes+=1
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            if not any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)):
                oldunsafe.append(((x,y,z),a0,b0))
    need(not high and not oldunsafe and probes==21336,'actual V5 floor or old eave safety changed')
    eligible={p for p in b if 0<=p[0]-X<H.shape[1]and 0<=p[2]-Z<H.shape[0]and F0[p[2]-Z,p[0]-X]and p[1]==int(T2[p[2]-Z,p[0]-X])+delta.get(p[::2],0)+1}
    need(len(eligible)==10334 and eligible<=e.keys(),'actual floor disconnected')
    return {'actualPriorHistoricalLocalDryDistancesExact':len(d0),'actualPriorReachableStances':len(d),'actualNewReachableStances':len(e),'actualOldBoundaryStancesExact':len(boundaries),'actualEligibleFloorAllConnected':len(eligible),'actualNewlyReachableHighStances':0,'actualAffectedNativeD8Probes':probes,'actualWholeKettleFacingD8Probes':whole,'actualNewOrOldNewOrKettleFacingUnsafeFalls':0,'actualNativeReciprocalTrailPositions':track,'actualNativeDarkTreadCenters':len(centers),'actualIndividuallyRootedSpruceTrees':reports}
def build(old,parent,v1,v2,v3,prior,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,v1,v2,v3,prior,surface))==(OLD,V7,V1,V2,V3,V4,SURFACE),'wrong exact Kettle wind-trail ancestry')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,guard)
    with ZipFile(v1)as a:r1=wide(a,*C,R)
    _,ed,bt,trees,tree_geometry,oldtrees=aprons(r1,H,F0,B,T,wall,lo,X,Z,extra);T2=T.copy()
    for(x,z),v in ed.items():T2[z-Z,x-X]+=v
    with ZipFile(v2)as a:r2=wide(a,*C,R)
    _,shape,wallmat,newroots,newtree,oldt,iso=slumps(r2,H,F0,B,T2,wall,lo,X,Z,extra,trees,tree_geometry)
    with ZipFile(parent)as a,ZipFile(prior)as b:hist=wide(a,*C,R);r=wide(b,*C,R)
    n,delta,paint,rootrecords,treeproof,original_tree,track=sculpt(r,H,F0,B,T2,X,Z,newroots,newtree)
    edits={p:n.get(p)for p in r.keys()|n.keys()if r.get(p)!=n.get(p)};added=n.keys()-r.keys();removed=r.keys()-n.keys()
    need((len(added),len(removed),len(edits)-len(added)-len(removed),sum(v!=0 for v in delta.values()))==(715,317,678,398)and removed<=original_tree and not edits.keys()&hist.keys()and all(p[::2]not in guard and H[p[2]-Z,p[0]-X]for p in edits),'old/protected/safety eave state touched')
    seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in n and(p[0]+i,p[1]+j,p[2]+k)not in added for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual new drift/tree blocks detached')
    report=review(hist,r,n,H,F0,B,T2,X,Z,delta,paint,rootrecords,treeproof,original_tree,track)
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
        need(sum(v['added']for v in results.values())==715 and sum(v['removed']for v in results.values())==317 and sum(v['materialChanges']for v in results.values())==678,'actual trail delta census differs')
        meta['dry_blocks']+=len(added)-len(removed);record={'schema':'origins/frostpine-kettle-native-windscoured-trail/1','base':V4,'actualAddedRootedNativeVoxels':len(added),'actualRemovedOnlyFormerNewSpruceVoxels':len(removed),'actualMaterialChanges':len(edits)-len(added)-len(removed),'actualRaisedWindDriftGroundColumns':sum(v!=0 for v in delta.values()),'actualHistoricalAndSafetyStatesUnchanged':True,'actualProtectedColumnsUntouched':True,'regions':results,**report,'nativeActivation':False,'visualApproval':False}
        meta['composition']['frostpineWindscouredTrail']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native meandering dry trail, wind snow drifts and clustered rooted spruce.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and review(hist,r,after,H,F0,B,T2,X,Z,delta,paint,rootrecords,treeproof,original_tree,track)==report,'actual encoded wind-scoured trail topology/raw differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','v1','v2','v3','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
