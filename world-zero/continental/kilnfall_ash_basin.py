"""Moltres enclosed native void: distinct dry volcanic watershed, OFF."""
from stormcatch_basin import *
from math import exp
from collections import deque
from scipy.ndimage import binary_fill_holes,label,distance_transform_edt,minimum_filter,binary_dilation
PARENT='4ac05523217dd39d6334a84ae5078ed21ee83f53d8d5116727ab75548b09b63b'
OLD=BASE;CENTER=(-1377,1909);R=45;LANDMARK=(-1400,1840);NAME='Kilnfall Ash Basin'
BAFFLES=((-1383,111,1910),(-1369,115,1908))
def kilnplan(old,surface,g):
    owner=np.load(surface)['owner'];hi,cap,water,*_=actual_surface(old);occ=hi!=-999
    l,n=label(binary_fill_holes(occ)&~occ);ct=np.bincount(l.ravel());ct[0]=0;H=l==np.argsort(ct)[-2]
    need(int(H.sum())==100843 and np.all(owner[H]==3),'wrong wholly Moltres historical void')
    jj,ii=np.nonzero(H);x0,z0=ii.min()-10,jj.min()-10;x1,z1=ii.max()+11,jj.max()+11
    H=H[z0:z1,x0:x1];O=hi[z0:z1,x0:x1].copy();X,Z=np.meshgrid(np.arange(x0,x1)+X0,np.arange(z0,z1)+Z0);Xs,Zs=int(X[0,0]),int(Z[0,0])
    need(not any((x,z)in g for x,z in zip(X[H],Z[H])),'protected raw column in native void')
    boundary=H&binary_dilation(~H&(O!=-999));gate=boundary&(X>=-1382)&(X<=-1370)&(Z>=1904);rim={}
    for j,i in zip(*np.nonzero(gate)):
        for a,b in D4:
            if not H[j+b,i+a]and O[j+b,i+a]!=-999:rim[i+a,j+b]=int(O[j+b,i+a])
    need(int(gate.sum())==len(rim)==13,'modeled broad southern gate differs')
    ramp=O.copy()
    for (i,j),y in rim.items():
        for a in range(-5,6):
            for b in range(0,8):
                if O[j+b,i+a]!=-999:ramp[j+b,i+a]=max(ramp[j+b,i+a],y-abs(a)-abs(b))
    raised=(ramp>O)&(O!=-999);need(int(raised.sum())==60 and int((ramp[raised]-O[raised]).sum())==113 and not any((int(x),int(z))in g for x,z in zip(X[raised],Z[raised])),'actual protected/ramp scope differs')
    pin=np.full(H.shape,-999,np.int16)
    for j,i in zip(*np.nonzero(gate)):
        hs=[ramp[j+b,i+a]for a,b in D4 if not H[j+b,i+a]and O[j+b,i+a]!=-999];pin[j,i]=max(hs)-1
    dist,ind=distance_transform_edt(H,return_indices=True);near=O[ind[0],ind[1]].astype(np.float32)
    ch=X-(-1540+75*np.sin((Z-1470)/145)+18*np.sin((Z-1500)/48));ch2=X-(-1650+32*np.sin((Z-1580)/75))
    basin=96+5*np.sin(X/70+Z/98)+3*np.cos(Z/43-X/81)-12*np.exp(-(ch/24)**2)-5*np.exp(-(ch2/18)**2)
    ridge=13*np.exp(-((X+1710)/62)**2-((Z-1600)/115)**2)+17*np.exp(-((X+1440)/51)**2-((Z-1570)/95)**2)+7*np.exp(-((X+1520)/55)**2-((Z-1780)/60)**2)
    N=np.rint(basin+ridge+np.maximum(0,near-basin-ridge-9)*np.exp(-dist/37)).astype(np.int16);N[~H]=-999
    nearMin=minimum_filter(np.where(O!=-999,O,300),size=3,mode='constant',cval=300);N[boundary&~gate]=np.minimum(N[boundary&~gate],nearMin[boundary&~gate]-5);N[gate]=pin[gate]
    with TemporaryDirectory(prefix='origins-kilnfall-grade-')as td:
        stem=td+'/g';helper=td+'/helper';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(Path(__file__).with_name('MacroTerrainGrid.cpp')),'-o',helper],check=True)
        for k,v,dt in [('foot',H,np.uint8),('seed',gate,np.uint8),('height',N,'<i2'),('basin',H,np.uint8),('barrier',np.zeros_like(H),np.uint8),('pin',pin,'<i2')]:np.ascontiguousarray(v,dtype=dt).tofile(stem+'.'+k)
        subprocess.run([helper,'grade',str(H.shape[0]),str(H.shape[1]),stem],check=True)
        T=np.fromfile(stem+'.graded',dtype='<i2').reshape(H.shape);reach=np.fromfile(stem+'.reachable',np.uint8).reshape(H.shape)
    need(int(reach.sum())==100843 and (int(T[H].min()),int(T[H].max()))==(87,147),'wrong full prospective Moltres grade')
    links=[]
    for j,i in zip(*np.nonzero(boundary)):
        for a,b in D4:
            if not H[j+b,i+a]and O[j+b,i+a]!=-999 and abs(int(T[j,i])-int(ramp[j+b,i+a]))<=1:links.append(((int(X[j,i]),int(T[j,i])+1,int(Z[j,i])),(int(X[j+b,i+a]),int(ramp[j+b,i+a])+1,int(Z[j+b,i+a]))))
    need(len(links)==15,'planned old/new contacts differ')
    extra={}
    for j,i in zip(*np.nonzero(raised)):
        x,z=int(X[j,i]),int(Z[j,i]);Y=int(ramp[j,i]);y0=int(O[j,i])
        for y in range(y0+1,Y+1):extra[x,y,z]='minecraft:polished_blackstone'if y==Y else'minecraft:tuff'
    for x,y,z in BAFFLES:
        need((x,z)not in g and int(O[z-Zs,x-Xs])==y-1,'old retaining baffle root differs')
        for q in range(y,y+6):extra[x,q,z]='minecraft:polished_blackstone_bricks'if q<y+5 else'minecraft:cracked_polished_blackstone_bricks'
    def top(x,z):
        i,j=x-Xs,z-Zs;need(0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i],'structure outside Moltres basin')
        return int(T[j,i])
    # Hand-placed abandoned ash settling works, not reusable furnace arch.
    # Three broken containment piers and low irregular surviving channel
    # walls with a broad open pedestrian lane at the western face.
    lx,lz=LANDMARK
    for dx,dz,w,h0 in [(-8,-4,3,6),(-5,-4,2,5),(5,-5,4,8),(7,2,3,7),(5,5,2,5)]:
        for i in range(w):
            for j in range(2):
                x,z=lx+dx+i,lz+dz+j;Y=top(x,z)
                for q in range(1,h0+1-(i%2)):
                    extra[x,Y+q,z]='minecraft:polished_blackstone_bricks' if q<h0-2 else 'minecraft:basalt' if q<h0-1 else 'minecraft:cracked_polished_blackstone_bricks'
    # Exposed copper oxidized measuring column beneath ruined east pier.
    for x,z in ((lx+6,lz-5),(lx+7,lz-5)):
        Y=top(x,z)
        for q in (3,4,5):extra[x,Y+q,z]='minecraft:oxidized_copper'
    # Wider geological silhouettes (low uneven basalt clasts, not a tree
    # grove copied from Zapdos). Each manually positioned at dry hillside
    # margins rather than saleable ore nodes.
    for cx,cz,L in [(-1412,1879,2),(-1389,1867,3),(-1433,1829,2),(-1415,1812,3),(-1380,1832,2),(-1440,1803,3),(-1425,1781,2)]:
        for i,j in ((0,0),(1,0),(0,1),(-1,0),(1,-1)):
            x,z=cx+i,cz+j
            if not H[z-Zs,x-Xs]:continue
            Y=top(x,z)
            for q in range(1,L+1-(abs(i)+abs(j)>1)):
                extra[x,Y+q,z]='minecraft:smooth_basalt' if q>1 else 'minecraft:blackstone'
    return H,T,O,ramp,Xs,Zs,extra,links
def material(x,y,z,Y):
    dep=Y-y;channel=x-(-1540+75*sin((z-1470)/145)+18*sin((z-1500)/48));ch2=x-(-1650+32*sin((z-1580)/75))
    phase=sin(x*.06+z*.041)+.55*cos(z*.07-x*.019)
    if dep==0:
        if abs(channel)<12+3*sin(z*.048)or abs(ch2)<8:return'minecraft:tuff'
        if abs(channel)<23 or abs(ch2)<16:return'minecraft:gray_terracotta'
        if phase>.72:return'minecraft:blackstone'
        if phase<-.65:return'minecraft:red_terracotta'
        return'minecraft:basalt' if phase>.07 else'minecraft:smooth_basalt'
    if dep<=3:return'minecraft:tuff'if abs(channel)<18 else'minecraft:basalt'if phase>.1 else'minecraft:terracotta'
    return'minecraft:stone'
def mainproof(raw,after,start):
    a,b=native_dry_graph(solids(raw)),native_dry_graph(solids(after));d,e=distances(a,start),distances(b,start)
    terminals=sorted(p for p in d if abs(p[0]-CENTER[0])==R or abs(p[2]-CENTER[1])==R)
    need((len(d),len(terminals),len(set(d)-set(e)))==(4636,218,60),'old local gate scope differs')
    newold=(set(e)&set(a))-set(d);need(len(newold)==15 and all(abs(p[0]-CENTER[0])<R and abs(p[2]-CENTER[1])<R for p in newold),'new old rim escape')
    need(all(e[p]==v for p,v in d.items()if p in e),'old route distance changed')
    for p in terminals:
        q1,q2=distances(a,p),distances(b,p);need(all(q1.get(q)==q2.get(q)for q in terminals),'old exact boundary distance changed')
    return {'actualPriorDryStances':len(d),'actualNewLocalDryStances':len(e),'actualOldNonprotectedRampStancesRemapped':60,'actualOldPreviouslyInaccessibleLocalRimStances':15,'actualOldAllBoundaryTerminalCount':218,'actualOldOrderedBoundaryPairsExact':218**2}
D8=tuple((i,j)for i in(-1,0,1)for j in(-1,0,1)if i or j)
AIR={'minecraft:air','minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}
def foundations(parent,H,T,O,X,Z,extra,g):
    # Strict actual feet/head/support interval on all native former
    # border neighbors. Never use a high cap as evidence of a safe foot.
    probes=defaultdict(list)
    for j,i in np.argwhere(H):
        Y=int(T[j,i])
        for a,b in D8:
            if not H[j+b,i+a]and O[j+b,i+a]!=-999:probes[i+a+X,j+b+Z].append(Y)
    jobs=defaultdict(set)
    for x,z in probes:jobs[region(x//16,z//16)].add(x//16%32+32*(z//16%32))
    witnesses=[];gaps=0
    with ZipFile(parent)as a:
        for n,idxs in jobs.items():
            rr=records(a.read(n));rx,rz=map(int,n[9:-4].split('.'))
            for idx in idxs:
                cx,cz=rx*32+idx%32,rz*32+idx//32;cols=defaultdict(dict)
                for (x,y,z),s in raw_states(rr[idx]).items():cols[x+cx*16,z+cz*16][y]=s['Name']
                for(x,z),ys in cols.items():
                    if(x,z)not in probes:continue
                    values=probes[x,z];miss=[Y for Y in values if not any(v not in AIR|{'minecraft:water'}and Y-3<=q<=Y+2 for q,v in ys.items())and not any((x,q,z)in extra for q in range(Y-3,Y+3))]
                    if not miss:continue
                    need((x,z)not in g and min(ys)>max(miss)+2 and set(ys)==set(range(min(ys),max(ys)+1)) and not any(v=='minecraft:water'for v in ys.values()),'unsafe inherited shell not safe to root')
                    lo=min(miss)-19;first=min(ys);gaps+=len(miss)
                    for y in range(lo,first):
                        need((x,y,z)not in extra,'old foundation collides with ramp/baffle')
                        extra[x,y,z]='minecraft:stone'if y<first-4 else'minecraft:basalt'
                    witnesses.append((x,z,lo,first,len(miss)))
    return witnesses,gaps
def build(old,parent,surface,guards,topo,out):
    need((h(old.read_bytes()),h(parent.read_bytes()),h(surface.read_bytes()))==(OLD,PARENT,SURFACE),'wrong exact old/parent/signed owner raster')
    g=guard_data(guards,topo);H,T,O,ramp,X,Z,extra,links=kilnplan(old,surface,g)
    witnesses,gaps=foundations(parent,H,T,O,X,Z,extra,g);foundation=sum(first-lo for x,z,lo,first,k in witnesses)
    jobs=defaultdict(lambda:defaultdict(list));byextra=defaultdict(dict)
    for j,i in zip(*np.nonzero(H)):
        x,z=X+int(i),Z+int(j);jobs[region(x//16,z//16)][x//16%32+32*(z//16%32)].append((x,z,int(T[j,i])))
    for (x,y,z),m in extra.items():
        n=region(x//16,z//16);idx=x//16%32+32*(z//16%32);byextra[n,idx][x%16,y,z%16]=m;jobs[n].setdefault(idx,[])
    proof={};total=0;newchunks=0;oldstates=0
    with ZipFile(parent)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];need(set(jobs)<=set(rows),'enclosed basin unexpectedly adds unrelated regions')
        oldlocal=wide(a,*CENTER,R)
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
                for x,z,Y in cols:
                    for y in range(Y-19,Y+1):added[x%16,y,z%16]=material(x,y,z,Y)
                e=byextra.get((n,idx),{});need(not added.keys()&e.keys(),'landmark intersects native floor');added.update(e)
                need(not added.keys()&before.keys()and not {q[::2]for q in before}&{(x%16,z%16)for x,z,Y in cols},'actual prior raw state/column overwritten')
                after=before|added;p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}))
                native=raw_states(p[idx]);need(native.keys()-raw.keys()==added.keys()and all(native[q]==v for q,v in raw.items())and all(native[q]=={'Name':v}for q,v in added.items()),'actual raw native state/extent differs')
                count+=len(added);witness+=len(raw)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in op.items()if i not in jobs[n]),'unrelated packet/header altered')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;rows[n]['chunks']+=len(new);zip_item(dst,n,rr);total+=count;newchunks+=len(new);oldstates+=witness
            proof[n]={'changedPackets':sorted(jobs[n]),'newPackets':new,'addedNativeBlocks':count,'exactOldRawStates':witness,'sourceRegion':h(orig),'targetRegion':h(rr)}
            print(n,'native added',total,'new chunks',newchunks,flush=True,file=sys.stderr)
        meta['dry_blocks']+=total;meta['terrain_chunks']+=newchunks
        record={'schema':'origins/kilnfall-ash-basin-native-review/1','base':PARENT,'original':OLD,'name':NAME,'realm':'Moltres','lore':'Dry volcanic catchment below the old Blackglass works; ash drainage gullies, basalt ridges and abandoned settling machinery. No permanent water or commercial resource authority.','actualNewTerrainColumns':int(H.sum()),'actualNativeAddedBlocks':total,'actualNativeNewChunks':newchunks,'actualOldRawStatesExactInChangedPackets':oldstates,'actualNewDryHeightRange':[87,147],'actualGateNewToOldContactsModeled':links,'actualGateRampColumns':60,'actualGateRampBlocks':113,'actualGateRetainingShoulderBlocks':12,'actualOriginalStrictPerimeterGapProbes':gaps,'actualHistoricalRimFoundationColumns':len(witnesses),'actualHistoricalRimFoundationBlocks':foundation,'actualHistoricalRimFoundationWitnesses':sorted(witnesses),'actualSettlingWorksCenterXZ':LANDMARK,'actualStructureExtraBlocks':len(extra)-125-foundation,'actualNoSourceWaterAdded':True,'regions':proof,'nativeActivation':False,'nativeSpawnApproved':False,'newPaidResourceAuthority':False,'stage33AuthorityRepinned':False,'visualApproval':False,'strictWholePerimeterReadbackRequired':True}
        meta['composition']['kilnfallAshBasin']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual rooted Moltres Kilnfall Ash Basin and abandoned settling works. No gameplay or authority.\n')
    start=(-1370,int(O[1918-Z,-1370-X])+1,1918)
    with ZipFile(out)as a:
        newlocal=wide(a,*CENTER,R);local=mainproof(oldlocal,newlocal,start)
        district=wide(a,-1390,1860,120);ng=native_dry_graph(solids(district));d=distances(ng,start)
        view=(-1400,int(T[1854-Z,-1400-X])+1,1854);need(view in d,'settling works view inaccessible')
    return {'archive':h(out.read_bytes()),**record,'actualNativeGateLocalTopology':local,'actualNativeGateToLandmarkDrySteps':d[view],'actualNativeLandmarkViewFeet':view,'actualBoundedBasinConnectedStances':len(d)}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
