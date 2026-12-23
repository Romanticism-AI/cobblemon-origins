"""Hand-profiled inherited Stormcatch cliff interruptions; no old-state edits."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from pathlib import Path
from zipfile import ZipFile
import json
from stormcatch_relief_gullies import (plan,BASE,guard_data,h,need,wide,solids,native_dry_graph,distances,
                                      region,records,payload,encode,rebuild,zip_item,raw_states,
                                      parse_chunk,chunk_nbt,nursery_opts,D6,D8)
V5='9eb0f87a281a54a290f62f867d1950fe95351023044865061705462671ea758d'
C=(1875,294);R=58;START=(1825,85,287)
PROFILES=[(276,[(0,5,5),(1,8,5),(2,10,4),(3,12,5),(4,13,5),(5,14,6),(6,12,5),(7,10,5),(8,7,5),(9,6,6)]),
          (295,[(0,4,6),(1,7,5),(2,10,5),(3,12,4),(4,13,5),(5,15,5),(6,15,6),(7,13,5),(8,10,5),(9,6,5),(10,4,6)]),
          (314,[(0,5,6),(1,8,5),(2,10,5),(3,12,5),(4,13,6),(5,10,6),(6,6,6)])]
def sculpt(r,H,T,O,X,Z):
    import numpy as np
    new=dict(r);rock={}
    # Three asymmetrical, hand-row fracture/talus profiles taper inward
    # from the inherited cliff. Tops remain at least four blocks below
    # original ledge; no new shortcut across the rim.
    for z0,rows in PROFILES:
        for dz,L,margin in rows:
            z=z0+dz;rim=int(np.nonzero(H[z-Z])[0].max()+X);top=int(O[z-Z,rim+1-X])
            for k in range(L):
                x=rim-k;F=int(T[z-Z,x-X]);Y=min(top-margin,max(F,top-margin-k//2-abs(k%4-1)))
                if Y-F<4:continue
                need(H[z-Z,x-X] and all((x,y,z)not in r for y in range(F+1,Y+1)),'existing native buttress collision')
                for y in range(F+1,Y+1):
                    m='tuff'if y-F<=2 else'andesite'if y<Y-1 else'stone'
                    if(k+dz)%5==0 and 4<=y-F<=6:m='cobbled_deepslate'
                    new[x,y,z]={'Name':'minecraft:'+m}
                rock[x,z]=Y
    # Seal ten isolated floor pockets discovered by independent full native
    # reachability audit of first spur prototype. All are inaccessible
    # from the prior route and rooted to the existing native floor.
    for x,z in [(1866,301),(1867,301),(1869,301),(1870,299),(1880,285),(1881,284),(1882,283),(1883,281),(1884,280),(1885,279)]:
        F=int(T[z-Z,x-X]);rim=int(np.nonzero(H[z-Z])[0].max()+X);Y=int(O[z-Z,rim+1-X])-5
        need(H[z-Z,x-X] and all((x,q,z)not in new for q in range(F+1,Y+1)),'isolated spur pocket not empty')
        for q in range(F+1,Y+1):new[x,q,z]={'Name':'minecraft:andesite'}
        rock[x,z]=Y
    return new,rock
def topology(old,r,new,rock):
    a=native_dry_graph(solids(r));b=native_dry_graph(solids(new));og=native_dry_graph(solids(old))
    d,e=distances(a,START),distances(b,START)
    boundary={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    changed={(x+i,z+j)for x,z in rock for i,j in D8}|set(rock)
    s=solids(new);probes=0
    for x,y,z in e:
        if(x,z)not in changed:continue
        for i,j in D8:
            probes+=1;xx,zz=x+i,z+j
            if (xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,yy,zz)in s and s[xx,yy,zz]!='minecraft:water'for yy in range(y-4,y)),'actual exposed unsupported cliff drop')
    need((len(d),len(e),len(boundary),len(rock))==(7141,6872,260,269)and boundary<=e.keys()and e.keys()<=d.keys(),'actual local cliff connectivity/old boundary differs')
    need(all(a.get(p)==b.get(p)for p in og),'actual old native dry adjacency changed')
    return {'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(boundary),'actualOldLocalDryAdjacenciesExact':len(og),'actualNewlyReachableStances':0,'actualRockSpurColumns':len(rock),'actualAffectedD8Probes':probes,'actualAffectedUnsafeFalls':0}
def build(old,parent,surface,guards,topo,out):
    need((h(old.read_bytes()),h(parent.read_bytes()))==(BASE,V5),'wrong exact original/fully rooted parent')
    guard=guard_data(guards,topo);H,T,O,ramp,X,Z,*_=plan(old,surface,guard)
    with ZipFile(old)as a,ZipFile(parent)as p:o=wide(a,*C,R);r=wide(p,*C,R)
    new,rock=sculpt(r,H,T,O,X,Z);added=new.keys()-r.keys()
    need(len(added)==2181 and not added&o.keys()and all(p[::2]not in guard for p in added),'historical/guard state touched')
    roots={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in r for i,j,k in D6)};seen=set(roots);queue=deque(roots)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'detached cliff spur')
    review=topology(o,r,new,rock);by=defaultdict(lambda:defaultdict(dict))
    for x,y,z in added:cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=new[x,y,z]
    proof={}
    with ZipFile(parent)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n);need(h(orig)==rows[n]['sha256'],'wrong exact parent region')
            if n not in by:zip_item(dst,n,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=0
            for idx,e in by[n].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32
                opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                oldraw=raw_states(op[idx]);before=parse_chunk(payload(op[idx]),cx,cz,**opts);after=dict(before);need(not e.keys()&oldraw.keys(),'occupied exact native spur cell')
                after.update({q:v['Name']for q,v in e.items()})
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need(all(bb.get(q)==v for q,v in oldraw.items())and bb.keys()-oldraw.keys()==e.keys()and all(bb[q]==v for q,v in e.items()),'native existing raw changed or spur mismatch');count+=len(e)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[n]),'unrelated packet altered')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;zip_item(dst,n,rr);proof[n]={'changedPackets':sorted(by[n]),'actualAdded':count,'sourceRegion':h(orig),'targetRegion':h(rr)}
        need(sum(v['actualAdded']for v in proof.values())==len(added),'wrong actual added census')
        meta['dry_blocks']+=len(added);record={'schema':'origins/stormcatch-hand-profiled-rim-spurs/1','base':V5,'actualAddedNativeBlocks':len(added),'actualAllAddedVoxelsRooted':len(seen),'actualHistoricalRawUnchanged':True,'actualProtectedColumnsTouched':0,'regions':proof,**review,'runtimeActivation':False,'visualApproval':False}
        meta['composition']['stormcatchRimSpurs']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native rooted cliff profile interruptions; no historical state edit.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==new and topology(o,r,after,rock)==review,'actual post-encoded cliff raw/topology differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
