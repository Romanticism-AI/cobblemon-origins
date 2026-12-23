"""Exact side-rooted non-accessible old rock supports; OFF safety-only."""
from frostpine_kettle_cirque import *
V3='5832be2ec53f3526b9c772e4a966ad491626137d0f4ff7d3f8d6980e8317d917'
def sculpt(r,H,X,Z):
    fix={}
    # Side-rooted high rock eaves block exposed old upper→lower drop
    # while retaining existing lower headroom. Underfill old elevated
    # shells without changing their historic cap.
    for x,z,lo,hi in [(-1664,-631,98,104),(-1688,-634,95,101),(-1702,-636,96,102),(-1739,-643,101,108),(-1738,-643,101,108),(-1663,-631,98,106),(-1662,-631,99,106),(-1740,-643,101,108)]:
        for y in range(lo,hi+1):fix[x,y,z]='minecraft:andesite'if y<hi-1 else'minecraft:calcite'
    for x,z in [(-1739,-642),(-1738,-642),(-1741,-643),(-1741,-642),(-1740,-642)]:
        first=min(q for(a,q,b)in r if a==x and b==z)
        for y in range(73,first):fix[x,y,z]='minecraft:andesite'
    # Preserve even *inaccessible* dry shield-top adjacency: eave cap
    # is at least five higher than adjacent actual native shield surface
    # wherever a new eave sits above its former old cap.
    tops={}
    for x,y,z in fix:tops[x,z]=max(y,tops.get((x,z),-999))
    for x,z in sorted(tops):
        oldcap=max(q for(a,q,b)in r if a==x and b==z)
        if tops[x,z]<oldcap:continue
        caps=[]
        for i,j in D8:
            xx,zz=x+i,z+j;ii,jj=xx-X,zz-Z
            if 0<=ii<H.shape[1]and 0<=jj<H.shape[0]and H[jj,ii]:
                ys=[q for(a,q,b)in r if a==xx and b==zz]
                if ys:caps.append(max(ys))
        if caps:
            y0=tops[x,z];Y=max(y0,max(caps)+5)
            for y in range(y0+1,Y+1):fix[x,y,z]='minecraft:andesite'if y<Y else'minecraft:calcite'
    need(len(fix)==200 and not fix.keys()&r.keys(),'actual old safety eave target occupied or wrong count')
    n=dict(r);n.update({p:{'Name':v}for p,v in fix.items()});return n,fix
def proof(hist,r,n,fix,H,X,Z):
    a0=native_dry_graph(solids(hist));a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d0,d,e=distances(a0,START),distances(a,START),distances(b,START)
    need(len(d0)==26447 and len(d)==36778 and d==e and all(e.get(p)==v for p,v in d0.items()),'actual old or new dry route changed')
    need(not(e.keys()&a0.keys()-d0.keys()),'new previously inaccessible historical stance')
    affected={(x+i,z+j)for x,y,z in fix for i in(-1,0,1)for j in(-1,0,1)}
    def scoped(p):
        x,y,z=p;ii,jj=x-X,z-Z
        near=1<=ii<H.shape[1]-1 and 1<=jj<H.shape[0]-1 and any(H[jj+b,ii+a]for a,b in D8+((0,0),))
        return near or(x,z)in affected
    def bad(raw):
        s=solids(raw);out=set();q=0
        for x,y,z in d:
            if not scoped((x,y,z)):continue
            for a,b in D8:
                xx,zz=x+a,z+b;q+=1
                if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
                if not any((xx,v,zz)in s and s[xx,v,zz]!='minecraft:water'for v in range(y-4,y)):out.add(((x,y,z),a,b))
        return q,out
    pre,before=bad(r);post,after=bad(n)
    need((pre,post,len(before),len(after),len(before-after))==(85208,85208,39,9,30)and after<=before,'new fall hazard or unexpected expanded scope')
    need(not any(1<=p[0]-X<H.shape[1]-1 and 1<=p[2]-Z<H.shape[0]-1 and any(H[p[2]-Z+j,p[0]-X+i]for i,j in D8+((0,0),))for p,a,b in after),'previous kettle-adjacent old hazards not all fixed')
    def contacts(graph):
        cardinal=set();diagonal=set()
        for x,y,z in graph:
            i,j=x-X,z-Z
            if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or H[j,i]:continue
            for a,b in D8:
                if not H[j+b,i+a]:continue
                for q in range(y-1,y+2):
                    if(x+a,q,z+b)in graph:(cardinal if(a,b)in D4 else diagonal).add(((x,y,z),(x+a,q,z+b)))
        return cardinal,diagonal
    aa,bb=contacts(a),contacts(b)
    need(len(aa[0])==15 and len(aa[1])==21 and aa==bb,'old safety additions create dry contacts across moraine shield')
    seen={p for p in fix if any((p[0]+i,p[1]+j,p[2]+k)in hist for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in fix and p not in seen:seen.add(p);queue.append(p)
    need(seen==fix.keys(),'actual new old-air eaves not six-face rooted to historical rock')
    return {'actualAllPriorCandidateDryDistancesExact':len(d),'actualAllPriorHistoricalDryDistancesExact':len(d0),'actualNewlyReachableStances':0,'actualSameExpandedD8ProbeCount':pre,'actualPriorExpandedHistoricalUnsafe':len(before),'actualRemainingExpandedHistoricalUnsafe':len(after),'actualResolvedHistoricalUnsafe':len(before-after),'actualNewUnsafeFalls':0,'actualRemainingKettleFacingHistoricalUnsafe':0,'actualResolvedProbeWitnesses':sorted(before-after),'actualRemainingWiderHistoricalProbeWitnesses':sorted(after),'actualAllOldNewD4AndDiagonalContactsExact':[len(aa[0]),len(aa[1])],'actualAllAddedVoxelsRootedToHistoricalRock':len(seen)}
def build(old,parent,prior,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior,surface))==(OLD,V7,V3,SURFACE),'wrong exact safety ancestry')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,*_=plan_cirque(old,surface,guard)
    with ZipFile(parent)as a,ZipFile(prior)as b:hist=wide(a,*C,R);r=wide(b,*C,R)
    n,fix=sculpt(r,H,X,Z)
    need(not fix.keys()&hist.keys()and len({p[::2]for p in fix})==13 and all(p[::2]not in guard and not H[p[2]-Z,p[0]-X]for p in fix),'protected/historical raw or new basin edited')
    result=proof(hist,r,n,fix,H,X,Z);by=defaultdict(lambda:defaultdict(dict))
    for(x,y,z),v in fix.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
    regions={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong exact prior region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));cnt=0
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);before=parse_chunk(payload(op[idx]),cx,cz,**opts);need(not ed.keys()&src.keys(),'actual old air target occupied');after=before|ed
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need(all(bb.get(q)==v for q,v in src.items())and bb.keys()-src.keys()==ed.keys()and all(bb[q]=={'Name':v}for q,v in ed.items()),'actual existing old raw changed or eave addition mismatch');cnt+=len(ed)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated region packet altered')
            rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=cnt;zip_item(dst,name,rr);regions[name]={'actualAdded':cnt,'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr)}
        need(sum(v['actualAdded']for v in regions.values())==200,'actual native old support census differs')
        meta['dry_blocks']+=200;record={'schema':'origins/frostpine-actual-old-ledge-eaves/1','base':V3,'actualAddedOldAirOnlyNativeBlocks':200,'actualAffectedOldNonprotectedColumns':13,'actualAllHistoricalRawStateValuesUnchanged':True,'actualProtectedColumnsTouched':0,'regions':regions,**result,'runtimeActivated':False,'visualApproval':False}
        meta['composition']['frostpineHistoricalSafetyEaves']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native actual old rock ledge air-only safety eaves, no route or authority change.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and proof(hist,r,after,fix,H,X,Z)==result,'actual post-encoded old safety evidence differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
