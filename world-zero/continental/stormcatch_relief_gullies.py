"""Hand-row native Stormcatch relief interruptions and sheltered mixed woodland; OFF."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from pathlib import Path
from zipfile import ZipFile
from math import sin,cos,hypot
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from stormcatch_basin import plan,BASE
from macro_native_landmass_build import h,need,region,records,payload,encode,rebuild,zip_item,raw_states
from offline_anvil import parse_chunk,chunk_nbt
from verify_early_nursery_world_combined import nursery_opts
from main_route_rock_relief import guard_data,solids
from late_cold_shore_habitats import wide
from verify_macro_late_landmarks import native_dry_graph,distances
V3='75f6a1069066f1ade63de2c9ecd35e618306e99e26bd2466728b580d355a828c'
C=(1825,280);R=55;START=(1775,65,289)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
D8=tuple((i,j)for i in(-1,0,1)for j in(-1,0,1)if i or j)
def state(v):
    return {'Name':v,'Properties':{'distance':'7','persistent':'true','waterlogged':'false'}} if v in ('minecraft:oak_leaves','minecraft:birch_leaves') else {'Name':v}
def sculpt(r,m,H,T,X,Z):
    roots=[p for p in m['actualTreeRoots'] if 1790<=p[0]<=1870 and 235<=p[2]<=335]
    protect={(x+i,z+j)for x,y,z,v in roots for i in range(-5,6)for j in range(-5,6)}
    def top(x,z):return int(T[z-Z,x-X])
    ed={};delta={};mat={}
    def grade(x,z,v,k):
     if not H[z-Z,x-X] or(x,z)in protect:return
     Y=top(x,z)
     # Extra canopy or native structure above surface refuses actual change.
     if any((x,yy,z)in r for yy in range(Y+1,Y+13)):return
     if v!=0:delta[x,z]=v
     mat[x,z]=k
    # two actual carved crooked gully profiles, following the downhill x-axis;
    # irregular row strips chosen deliberately to avoid rooted treeline.
    north=[(1806,255),(1812,254),(1818,252),(1824,253),(1830,255),(1836,257),(1842,256),(1848,254)]
    south=[(1806,309),(1812,311),(1818,313),(1824,312),(1830,310),(1836,308),(1842,310),(1848,313)]
    for cfg in(north,south):
     for (a,b),(c,d)in zip(cfg,cfg[1:]):
      for x in range(a,c+1):
       cz=round(b+(d-b)*(x-a)/(c-a))
       for dz in range(-4,5):
        # taper at ends so no hard cut line from parent terrain.
        depth=2 if abs(dz)<=1 and 1809<=x<=1845 else 1 if abs(dz)<=3 else 0
        grade(x,cz+dz,-depth,'gully'if abs(dz)<=1 else'bank')
    # Individual talus terraces whose contours interrupt the planar slope.
    rows=[(263,1813,1817),(264,1810,1820),(265,1810,1822),(266,1811,1823),(267,1810,1824),(268,1811,1825),(269,1812,1826),(270,1813,1826),(271,1813,1825),(272,1815,1824),(273,1817,1822)]
    for z,a,b in rows:
     for x in range(a,b+1):
      depth=min(x-a,b-x,z-262,274-z)
      grade(x,z,1 if depth<=1 else 2 if depth<=3 else 3,'talus')
    rows2=[(316,1815,1824),(317,1813,1827),(318,1812,1828),(319,1812,1830),(320,1813,1830),(321,1814,1831),(322,1815,1831),(323,1817,1829),(324,1818,1828),(325,1820,1826)]
    for z,a,b in rows2:
     for x in range(a,b+1):
      depth=min(x-a,b-x,z-315,326-z)
      grade(x,z,1 if depth<=1 else 2 if depth<=3 else 3,'talus')

    # Three rooted jagged talus spurs, irregular row silhouettes hand-authored.
    # Broad crag rises 5+ above existing hillside, never a thin repeated column.
    rock={}
    for z,a,b in [(263,1838,1842),(264,1835,1844),(265,1834,1846),(266,1834,1847),(267,1833,1847),(268,1834,1848),(269,1834,1848),(270,1835,1847),(271,1835,1846),(272,1836,1846),(273,1838,1844),(274,1839,1842)]:
     for x in range(a,b+1):
      if(x,z)in protect or not H[z-Z,x-X]:continue
      core=min(x-a,b-x,z-262,275-z);rock[x,z]=7+min(3,max(0,core))
    # Smaller irregular low-foot talus boulders, varied contour.
    for cx,cz,profile in [(1808,286,[(0,-1,1),(-1,-2,1),(1,-2,2),(2,-1,1)]),(1812,300,[(0,-2,2),(-1,-1,2),(1,-2,1),(2,-1,1)])]:
     for dz,a,b in profile:
      for dx in range(a,b+1):
       x,z=cx+dx,cz+dz
       if (x,z)not in protect and H[z-Z,x-X]:rock[x,z]=1+(abs(dx)<=1 and abs(dz)<=1)
    # test actual local raw changes, no earlier occupied world or tree edits
    new=dict(r)
    for (x,z),v in delta.items():
     Y=top(x,z);Q=Y+v
     if v<0:
      for yy in range(Q+1,Y+1):new.pop((x,yy,z))
     else:
      for yy in range(Y+1,Q+1):new[x,yy,z]={'Name':'minecraft:andesite'}
    for (x,z),k in mat.items():
     Y=top(x,z)+delta.get((x,z),0)
     new[x,Y,z]={'Name':'minecraft:clay'if k=='gully'else 'minecraft:moss_block'if k=='bank'else 'minecraft:tuff'}

    for(x,z),q in rock.items():
     Y=top(x,z)+delta.get((x,z),0)
     for k in range(1,q+1):
      if (x,Y+k,z)in new:break
      new[x,Y+k,z]={'Name':'minecraft:'+('tuff'if k<=2 else'cobbled_deepslate'if k==3 and q>=5 else 'andesite'if k<q else'stone')}
     else:continue
     raise ValueError('rock collided')
    # Rooted distinct oak/birch tree forms: no generation noise/grid, each
    # position deliberately near a gully/bank. No alteration to the original
    # 54 tree roots, preserve all existing native block states above floor.
    def tree_shape(kind,x,y,z,H,v):
     b={};log='minecraft:'+kind+'_log';leaf='minecraft:'+kind+'_leaves'
     sx=1 if v%2 else-1;sz=1 if v%3 else-1
     for k in range(1,H+1):
      dx=sx if k>=H-2 and kind=='birch' else 0
      b[x+dx,y+k,z]=log
      if dx and k==H-2:b[x,y+k,z]=log
     if kind=='oak':
      b[x+sx,y+H-2,z]=log;b[x+2*sx,y+H-1,z]=log;b[x+sx,y+H-1,z]=log
      for q,r0,ox,oz in [(H-2,2,sx,0),(H-1,3,sx,0),(H,3,0,sz),(H+1,2,-sx,sz)]:
       for i in range(-r0,r0+1):
        for j in range(-r0,r0+1):
         if i*i+j*j<=r0*r0+1 and (i,j)!=(r0,r0):b.setdefault((x+i+ox,y+q,z+j+oz),leaf)
     else:
      for q,r0 in [(H-3,1),(H-2,2),(H-1,2),(H,2),(H+1,1)]:
       for i in range(-r0,r0+1):
        for j in range(-r0,r0+1):
         if abs(i)+abs(j)<=r0+1:b.setdefault((x+i+sx,y+q,z+j),leaf)
     return b
    trees4=[]
    for x,z,kind,H0,var in [(1797,279,'oak',7,6),(1803,276,'birch',9,5),(1804,289,'birch',9,2),(1797,294,'oak',7,7),(1800,307,'oak',7,9),(1805,301,'birch',9,13),(1803,317,'birch',9,3),(1795,314,'oak',7,8),(1807,250,'birch',10,11),(1807,309,'birch',10,10)]:
     if (x,z)in protect or(x,z)in rock:continue
     Y=top(x,z)+delta.get((x,z),0);shape=tree_shape(kind,x,Y,z,H0,var)
     if any(p in new or not H[p[2]-Z,p[0]-X]for p in shape):continue
     new.update({p:state(v)for p,v in shape.items()});new[x,Y,z]={'Name':'minecraft:moss_block'};trees4.append((kind,x,Y,z,H0,var))

    new[1806,66,286]={'Name':'minecraft:andesite'}

    return new,delta,mat,rock,trees4
def topology(r,new,delta,mat,rock):
    a=native_dry_graph(solids(r));b=native_dry_graph(solids(new));d=distances(a,START);e=distances(b,START)
    need(len(d)==11485 and len(e)==11341 and len(delta)==854 and len(rock)==165,'actual relief mobility scope differs')
    boundary={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need(boundary<=e.keys(),'actual old new-basin local boundary disconnected')
    changed={(x,z)for x,z in mat}|set(rock)|{(p[0],p[2])for p in new.keys()-r.keys()}
    affected={(x+i,z+j)for x,z in changed for i in(-1,0,1)for j in(-1,0,1)}
    s=solids(new);probes=0
    for x,y,z in e:
        if (x,z)not in affected:continue
        for i,j in D8:
            probes+=1;xx,zz=x+i,z+j
            if (xx,y,zz)in s or (xx,y+1,zz)in s:continue
            need(any((xx,yy,zz)in s and s[xx,yy,zz]!='minecraft:water'for yy in range(y-4,y)),'actual newly changed relief has unsupported drop')
    need(not any(p not in d and s.get((p[0],p[1]-1,p[2]),'').endswith('leaves')for p in e),'new accessible tree canopy')
    return {'actualLocalPriorReachableStances':len(d),'actualLocalNewReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(boundary),'actualChangedGroundColumns':len(delta),'actualRockOutcropColumns':len(rock),'actualAffectedD8Probes':probes,'actualAffectedUnsafeFalls':0,'actualNewlyReachableTreeCanopies':0}
def build(base,parent,surface,guards,topo,out):
    need((h(base.read_bytes()),h(parent.read_bytes()))==(BASE,V3),'wrong exact Stormcatch prior geometry')
    g=guard_data(guards,topo);H,T,old,ramp,X,Z,extra,trees,links=plan(base,surface,g)
    with ZipFile(base)as a,ZipFile(parent)as p:
        oldlocal=wide(a,*C,R);r=wide(p,*C,R);m=json.loads(p.read('geometry-receipt.json'))['composition']['stormcatchBasin']
    new,delta,mat,rock,trees4=sculpt(r,m,H,T,X,Z)
    edits={p:new.get(p)for p in r.keys()|new.keys()if r.get(p)!=new.get(p)}
    added=set(new)-r.keys();removed=set(r)-new.keys()
    need(not edits.keys()&oldlocal.keys()and all(p[::2]not in g and H[p[2]-Z,p[0]-X]for p in edits),'historic e549 raw cell or protected terrain altered')
    need(len(trees4)==10,'actual distinct rooted mixed forest count differs')
    roots={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in new and(p[0]+i,p[1]+j,p[2]+k)not in added for i,j,k in D6)}
    reached=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in reached:reached.add(p);q.append(p)
    need(reached==added,'actual new talus/vegetation has detached voxels')
    review=topology(r,new,delta,mat,rock)
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),v in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    proof={}
    with ZipFile(base)as oldarc,ZipFile(parent)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n);need(h(orig)==rows[n]['sha256'],'exact prior region differs')
            if n not in by:zip_item(dst,n,orig);continue
            op=records(orig);oldpack=records(oldarc.read(n));p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
            for idx,e in by[n].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                before=parse_chunk(payload(op[idx]),cx,cz,**opts);after=dict(before);prior=raw_states(oldpack[idx])if idx in oldpack else {}
                need(not e.keys()&prior.keys(),'actual historical packet raw edited')
                for q,v in e.items():
                    if v is None:need(q in after,'actual removal missing');del after[q]
                    else:after[q]=v['Name']
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));aa,bb=raw_states(op[idx]),raw_states(p[idx])
                need({q for q in aa.keys()|bb.keys()if aa.get(q)!=bb.get(q)}==e.keys()and all(bb.get(q)==v for q,v in e.items()),'actual independent native raw delta differs')
                count['added']+=len(bb.keys()-aa.keys());count['removed']+=len(aa.keys()-bb.keys());count['materialChanges']+=len(e)-(len(bb.keys()-aa.keys())+len(aa.keys()-bb.keys()))
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[n]),'unrelated native packet altered')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,n,rr);proof[n]={'changedPackets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        need(sum(v['added']for v in proof.values())==len(added)and sum(v['removed']for v in proof.values())==len(removed),'actual independent native change census differs')
        meta['dry_blocks']+=len(added)-len(removed)
        record={'schema':'origins/stormcatch-authored-relief-gullies/1','base':V3,'original':BASE,'actualAddedNativeBlocks':len(added),'actualRemovedFormerBasinOnlyBlocks':len(removed),'actualMaterialOnlyChanges':len(edits)-len(added)-len(removed),'actualAllNewVoxelsRooted':len(reached),'actualNewMixedTreeRoots':trees4,'actualOldE549RawCellsUntouched':True,'regions':proof,**review,'visualApproval':False,'runtimeActivation':False,'newPaidResourceAuthority':False}
        meta['composition']['stormcatchAuthoredReliefGullies']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF hand-row rocky relief, dry gullies and mixed woodland. No runtime or authority.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==new and topology(r,after,delta,mat,rock)==review,'actual post-encoded relief mobility or raw differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('base','parent','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
