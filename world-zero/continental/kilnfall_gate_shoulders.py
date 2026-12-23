"""Integrated native retaining shoulders instead of isolated baffle posts."""
from kilnfall_ash_basin import *
V2='ead20485acc42ab74ee467123eb22c55a017fa9b34b40df823f90a2dc1f11ef6'
POSTS=[(-1384,1910,5),(-1385,1910,4),(-1386,1910,4),(-1368,1908,5),(-1367,1908,4),(-1367,1907,4),(-1366,1907,3)]
START=(-1370,108,1918)
def sculpt(r):
    n=dict(r);edits={}
    for x,z,k in POSTS:
        Y=max(y for a,y,b in r if a==x and b==z)
        for y in range(Y+1,Y+k+1):
            edits[x,y,z]={'Name':'minecraft:polished_blackstone_bricks' if y<Y+k else'minecraft:cracked_polished_blackstone_bricks'}
    need(len(edits)==29 and not edits.keys()&r.keys(),'occupied native shoulder')
    n.update(edits);return n,edits
def review(r,n):
    a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d,e=distances(a,START),distances(b,START);need(len(d)==8152 and d==e,'actual gate dry route changed')
    s=solids(n);k=0
    for x,y,z in e:
        if not any(abs(x-a)<=1 and abs(z-b)<=1 for a,b,q in POSTS):continue
        for i,j in D8:
            k+=1;xx,zz=x+i,z+j
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)),'actual shoulder unsafe fall')
    return {'actualAllPriorGateReachableDistancesExact':len(d),'actualAffectedNativeD8Probes':k,'actualUnsafeFalls':0}
def build(parent,guards,topo,out):
    need(h(parent.read_bytes())==V2,'wrong prior native gate')
    g=guard_data(guards,topo);need(not any((x,z)in g for x,z,q in POSTS),'protected shoulder column')
    with ZipFile(parent)as a:r=wide(a,*CENTER,R)
    n,e=sculpt(r);result=review(r,n);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),v in e.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    proof={}
    with ZipFile(parent)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'prior native region differs')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=0
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);need(all(set(v)=={'Name'}for v in src.values())and not src.keys()&ed.keys(),'unexpected native state/occupied shoulder cell')
                after={q:v['Name']for q,v in src.items()};after.update({q:v['Name']for q,v in ed.items()})
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need(all(bb.get(q)==v for q,v in src.items())and bb.keys()-src.keys()==ed.keys()and all(bb[q]==v for q,v in ed.items()),'existing native raw changed');count+=len(ed)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet altered')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count;zip_item(dst,name,rr);proof[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),'actualAdded':count}
        need(sum(v['actualAdded']for v in proof.values())==29,'actual native addition census differs')
        meta['dry_blocks']+=29;record={'schema':'origins/kilnfall-actual-integrated-retaining-shoulders/1','base':V2,'actualAddedRootedNativeBlocks':29,'actualPriorHistoricalRawUnchanged':True,'actualNativeShoulderColumns':POSTS,'actualProtectedColumnsTouched':0,'regions':proof,**result,'runtimeActivation':False,'visualApproval':False}
        meta['composition']['kilnfallIntegratedShoulders']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF exact rooted integrated Blackglass gate retaining shoulders.\n')
    with ZipFile(out)as a:after=wide(a,*CENTER,R)
    need(after==n and review(r,after)==result,'actual encoded shoulder state/dry distances differ')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('parent','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
