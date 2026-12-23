"""Actual Articuno glacial side cirque; isolated safe broad access, OFF."""
from kilnfall_ash_basin import *
from scipy.ndimage import maximum_filter
V7='171ded9458a7d158fc3e749c95d86c459b7057a22a46f9ee2567a5444affe109'
C=(-1675,-710);R=120;START=(-1671,97,-633);NAME='Frostpine Kettle Cirque';D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def plan_cirque(old,surface,guard):
    owner=np.load(surface)['owner'];hi,cap,water,*_=actual_surface(old);O=hi!=-999;L,_=label(binary_fill_holes(O)&~O);H=L==L[-710-Z0,-1675-X0]
    need(int(H.sum())==11713 and np.all(owner[H]==1),'wrong actual Articuno enclosed void')
    jj,ii=np.nonzero(H);x0,z0=ii.min()-10,jj.min()-10;x1,z1=ii.max()+11,jj.max()+11
    H=H[z0:z1,x0:x1];prior=hi[z0:z1,x0:x1].copy();X,Z=np.meshgrid(np.arange(x0,x1)+X0,np.arange(z0,z1)+Z0);Xs,Zs=int(X[0,0]),int(Z[0,0]);need(not any((x,z)in guard for x,z in zip(X[H],Z[H])),'protected prior columns in native void')
    dist=distance_transform_edt(H);barrier=H&(dist<=2.1)&~((X>=-1681)&(X<=-1669)&(Z>=-639));F0=H&~barrier
    boundary=F0&binary_dilation(~H&(prior!=-999));gate=boundary&(X>=-1681)&(X<=-1669)&(Z>=-639)
    need((int(gate.sum()),int(barrier.sum()),int(F0.sum()))==(13,833,10880),'modeled gate/moraine scope differs')
    pin=np.full(H.shape,-999,np.int16)
    for j,i in zip(*np.nonzero(gate)):
        hs=[prior[j+b,i+a]for a,b in D4 if not H[j+b,i+a]and prior[j+b,i+a]!=-999];pin[j,i]=max(hs)-1
    ch=X-(-1671+13*np.sin((Z+720)/33));base=88+3*np.sin(X/28+Z/40)+2*np.cos(Z/20-X/31)-5*np.exp(-(ch/9)**2)+7*np.exp(-((X+1698)/22)**2-((Z+742)/37)**2)
    N=np.rint(base).astype(np.int16);N[~F0]=-999;N[gate]=pin[gate]
    with TemporaryDirectory(prefix='origins-articuno-kettle-grade-')as td:
        stem=td+'/g';helper=td+'/helper';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(Path(__file__).with_name('MacroTerrainGrid.cpp')),'-o',helper],check=True)
        for k,v,dt in [('foot',F0,np.uint8),('seed',gate,np.uint8),('height',N,'<i2'),('basin',F0,np.uint8),('barrier',np.zeros_like(F0),np.uint8),('pin',pin,'<i2')]:np.ascontiguousarray(v,dtype=dt).tofile(stem+'.'+k)
        subprocess.run([helper,'grade',str(H.shape[0]),str(H.shape[1]),stem],check=True)
        T=np.fromfile(stem+'.graded',dtype='<i2').reshape(H.shape);reach=np.fromfile(stem+'.reachable',np.uint8).reshape(H.shape)
    need((int(reach.sum()),int(T[F0].min()),int(T[F0].max()))==(10880,81,98),'wrong actual prospective floor grade')
    maxold=maximum_filter(prior,size=7,mode='constant',cval=-999);maxnew=maximum_filter(np.where(F0,T,-999),size=5,mode='constant',cval=-999);wall=np.maximum(maxold,maxnew)+6
    # Irregular glacial moraine skyline, model only above the already-safe
    # baseline wall, no lower passage into another old route.
    variation=np.rint(1.4*np.maximum(0,np.sin(X*.11+Z*.05))+.8*np.maximum(0,np.cos(Z*.13-X*.04))).astype(np.int16)
    wall=wall+variation
    lo=T-19
    for j,i in np.argwhere(barrier):
        near=[int(T[j+b,i+a])for a,b in D8 if F0[j+b,i+a]]
        lo[j,i]=(min(near)if near else 87)-19
    # Actual naturals: staggered hand-placed spruce and split calcite
    # erratic, not active loot or mining nodes. Tall spruce bases clear.
    extra={};roots=[]
    def top(x,z):return int(T[z-Zs,x-Xs])
    def addtree(x,z,ht,profile):
        if not all(0<=x+i-Xs<H.shape[1]and 0<=z+j-Zs<H.shape[0]and F0[z+j-Zs,x+i-Xs]for i in range(-3,4)for j in range(-3,4)):return
        Y=top(x,z);tree={}
        for d in range(1,ht+1):tree[x,Y+d,z]='minecraft:spruce_log'
        for d,r0,ox,oz in [(ht-3,3,profile,0),(ht-2,2,0,0),(ht-1,2,0,-profile),(ht,1,0,0),(ht+1,0,0,0)]:
            for i in range(-r0,r0+1):
                for j in range(-r0,r0+1):
                    if abs(i)+abs(j)<=r0+1 and Y+d>top(x+i+ox,z+j+oz):tree.setdefault((x+i+ox,Y+d,z+j+oz),'minecraft:spruce_leaves')
        if any(p in extra or not F0[p[2]-Zs,p[0]-Xs]or p[1]<=top(p[0],p[2]) for p in tree):return
        extra.update(tree);roots.append((x,Y,z,ht))
    for x,z,ht,dx in [(-1691,-675,8,1),(-1684,-681,10,-1),(-1699,-684,8,-1),(-1688,-692,9,1),(-1702,-694,9,-1),(-1674,-698,8,1),(-1667,-709,10,-1),(-1682,-717,9,-1),(-1669,-725,8,1),(-1688,-729,10,1),(-1698,-735,9,-1)]:addtree(x,z,ht,dx)
    # A real rooted glacial erratic with broken calcite crown, naturally
    # asymmetrical silhouette and no standable high tops.
    lx,lz=-1682,-705
    for z,a,b in [(-708,-1685,-1682),(-707,-1687,-1680),(-706,-1688,-1679),(-705,-1688,-1679),(-704,-1687,-1678),(-703,-1686,-1679),(-702,-1684,-1680)]:
        for x in range(a,b+1):
            if not F0[z-Zs,x-Xs]:continue
            Y=top(x,z);k=5+min(3,max(0,min(x-a,b-x,z+708,-702-z)))
            if any((x,q,z)in extra for q in range(Y+1,Y+k+1)):continue
            for q in range(1,k+1):extra[x,Y+q,z]='minecraft:andesite'if q<=2 else'minecraft:calcite'if q>=k-1 else'minecraft:tuff'
    return H,F0,barrier,T,wall,lo,prior,Xs,Zs,extra,roots
def material(x,y,z,Y,iswall):
    dep=Y-y;ch=abs(x-(-1671+13*sin((z+720)/33)));phase=sin(x*.08+z*.052)+.45*cos(z*.07-x*.03)
    if iswall:
        if dep==0:return'minecraft:snow_block'if phase>=-.2 else'minecraft:calcite'
        if dep<=3:return'minecraft:calcite'if phase>.1 else'minecraft:tuff'
        return'minecraft:andesite'if dep<=10 else'minecraft:stone'
    if dep==0:
        if ch<4:return'minecraft:clay'
        if ch<9:return'minecraft:tuff'
        return'minecraft:snow_block'if phase>-.2 else'minecraft:andesite'
    if dep<=3:return'minecraft:tuff'if ch<12 else'minecraft:andesite'
    return'minecraft:stone'
def state_cirque(m):
    m=m if m.startswith('minecraft:') else'minecraft:'+m
    return {'Name':m,'Properties':{'distance':'7','persistent':'true','waterlogged':'false'}}if m=='minecraft:spruce_leaves'else{'Name':m}
def localproof(raw,n,H,F0,barrier,T,X,Z):
    a=native_dry_graph(solids(raw));b=native_dry_graph(solids(n));d,e=distances(a,START),distances(b,START)
    oldB={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d),len(e),len(oldB))==(26447,37261,588)and oldB<=e.keys()and d.keys()<=e.keys()and not(e.keys()&a.keys()-d.keys()) and all(e[p]==v for p,v in d.items()),'actual historical dry routes/boundary/new old access differs')
    links=[]
    for p in b:
        if p not in a:continue
        for q in b[p]:
            i,j=q[0]-X,q[2]-Z
            if 0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i]:links.append((p,q))
    need(len(links)==15 and all(-1681<=p[0]<=-1669 and -635<=q[2]<=-633 for p,q in links),'actual old/new gate contacts differ')
    oldends={p for p,q in links};need(len(oldends)==13,'actual thirteen gate old terminal scope differs')
    for p in oldends:
        q1,q2=distances(a,p),distances(b,p);need(all(q1.get(q)==q2.get(q)for q in oldends),'actual old gate pair gains shortcut')
    s=solids(n);probes=0;oldhazard=[];high=[];nativeOldFacing=set()
    for x,y,z in e:
        i,j=x-X,z-Z
        if not(1<=i<H.shape[1]-1 and 1<=j<H.shape[0]-1)or not any(H[j+b0,i+a0]for a0,b0 in D8+((0,0),)):continue
        if H[j,i]and (barrier[j,i]or y>int(T[j,i])+1):high.append((x,y,z))
        for a0,b0 in D8:
            xx,zz=x+a0,z+b0;probes+=1
            if not H[j,i]and H[j+b0,i+a0]:nativeOldFacing.add((x,y,z,a0,b0))
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            if not any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)):
                if not H[j,i]and not H[j+b0,i+a0]and (x,y,z)in d and not any((xx,q,zz)in raw for q in range(y-4,y+2)):oldhazard.append(((x,y,z),a0,b0))
                else:raise ValueError('actual new or old/new unsupported fall '+str((x,y,z,a0,b0)))
    need(not high and len(oldhazard)==7 and probes==88864,'unexpected high stance/local old historical hazard census')
    return {'actualHistoricLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(oldB),'actualAllPriorLocalDistancesExact':len(d),'actualNewOldStances':0,'actualOldGateOrderedDistancesExact':len(oldends)**2,'actualOldNewGateContacts':sorted(links),'actualNewlyReachableHighStances':0,'actualLocalD8StrictProbes':probes,'actualOldToNewVoidFacingProbesSafe':len(nativeOldFacing),'actualNewOrOldNewUnsafeFalls':0,'actualInheritedOldToOldUnsafeUnchanged':sorted(oldhazard)}
def build(old,parent,surface,guards,topo,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,surface))==(OLD,V7,SURFACE),'wrong exact Articuno origin/descendant/signed raster')
    g=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,extra,roots=plan_cirque(old,surface,g);need(len(roots)==11 and len(extra)==1366,'actual grove/erratic scope differs')
    jobs=defaultdict(lambda:defaultdict(list));byextra=defaultdict(dict)
    for j,i in np.argwhere(H):
        x,z=int(i+X),int(j+Z);Y=int(T[j,i]if F0[j,i]else wall[j,i]);jobs[region(x//16,z//16)][x//16%32+32*(z//16%32)].append((x,z,Y,int(lo[j,i]),bool(B[j,i])))
    for (x,y,z),m in extra.items():
        n=region(x//16,z//16);idx=x//16%32+32*(z//16%32);byextra[n,idx][x%16,y,z%16]=m;jobs[n].setdefault(idx,[])
    proof={};total=0;newchunks=0;oldstates=0
    with ZipFile(parent)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];need(set(jobs)<=set(rows),'enclosed cirque unexpectedly adds region')
        oldlocal=wide(a,*C,R)
        for n in sorted(rows):
            orig=a.read(n);need(h(orig)==rows[n]['sha256'],'prior region hash differs')
            if n not in jobs:zip_item(dst,n,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=0;new=[];witness=0
            for idx,cols in sorted(jobs[n].items()):
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz)
                opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                before=parse_chunk(payload(op[idx]),cx,cz,**opts)if idx in op else {};raw=raw_states(op[idx])if idx in op else {}
                if idx not in op:new.append(idx)
                added={}
                for x,z,Y,Y0,iswall in cols:
                    for y in range(Y0,Y+1):added[x%16,y,z%16]=material(x,y,z,Y,iswall)
                ex=byextra.get((n,idx),{});need(not added.keys()&ex.keys(),'grove overlaps native floor');added.update(ex)
                need(not added.keys()&before.keys()and not {q[::2]for q in before}&{(x%16,z%16)for x,z,Y,Y0,k in cols},'actual prior raw state/column overwritten')
                after=before|added;p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}))
                native=raw_states(p[idx]);need(native.keys()-raw.keys()==added.keys()and all(native[q]==v for q,v in raw.items())and all(native[q]==state_cirque(v)for q,v in added.items()),'actual native raw/extent differs')
                count+=len(added);witness+=len(raw)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in op.items()if i not in jobs[n]),'unrelated packet/header altered')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;rows[n]['chunks']+=len(new);zip_item(dst,n,rr);total+=count;newchunks+=len(new);oldstates+=witness
            proof[n]={'changedPackets':sorted(jobs[n]),'newPackets':new,'addedNativeBlocks':count,'exactOldRawStates':witness,'sourceRegion':h(orig),'targetRegion':h(rr)}
            print(n,'native added',total,'new chunks',newchunks,flush=True,file=sys.stderr)
        meta['dry_blocks']+=total;meta['terrain_chunks']+=newchunks
        record={'schema':'origins/frostpine-kettle-native-cirque/1','base':V7,'original':OLD,'realm':'Articuno','name':NAME,'lore':'Dry seasonal glacial kettle with enclosing moraine rock/snow, split calcite erratic and hand-located spruce lee. The real historic void edge is shielded except deliberate wide southern access. No new water/paid resource/spawns.','actualNativeNewTerrainColumns':int(H.sum()),'actualNativeInteriorFloorColumns':int(F0.sum()),'actualNativeMoraineShieldColumns':int(B.sum()),'actualNativeAddedBlocks':total,'actualNativeNewChunks':newchunks,'actualOldRawStatesExactInChangedPackets':oldstates,'actualNativeDryFloorHeightRange':[81,98],'actualNativeShieldHeightRange':[int(wall[B].min()),int(wall[B].max())],'actualHandPlacedNativeSpruceRoots':roots,'actualNativeExtraVegetationAndRock':len(extra),'actualNoSourceWaterAdded':True,'regions':proof,'nativeActivation':False,'newPaidResourceAuthority':False,'nativeSpawnApproved':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['frostpineKettleCirque']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native rooted Frostpine Kettle Cirque. No gameplay or authority.\n')
    with ZipFile(out)as a:
        newlocal=wide(a,*C,R);actual=localproof(oldlocal,newlocal,H,F0,B,T,X,Z);b=native_dry_graph(solids(newlocal));d=distances(b,START);view=(-1680,int(T[-690-Z,-1680-X])+1,-690);need(view in d,'actual kettle main grove view inaccessible')
    return {'archive':h(out.read_bytes()),**record,**actual,'actualMainGroveViewFeet':view,'actualGateToGroveViewDrySteps':d[view]}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
