"""Materialize actual enclosed Zapdos void as a broad playable storm watershed, OFF."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from math import sin,cos
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,sys,subprocess
import numpy as np
from scipy.ndimage import binary_fill_holes,label,binary_dilation,distance_transform_edt,minimum_filter
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from derive_native_realm_biome_quart_plan import actual_surface,BASE,SURFACE,X0,Z0
from macro_native_landmass_build import h,need,region,records,payload,encode,rebuild,zip_item,raw_states
from offline_anvil import parse_chunk,chunk_nbt
from verify_early_nursery_world_combined import nursery_opts
from late_cold_shore_habitats import wide
from main_route_rock_relief import solids,guard_data
from verify_macro_late_landmarks import native_dry_graph,distances,ray
from verify_fulgar_turtwig_independent_bank import eye
from macro_woodland import tree
from fractions import Fraction as F
D4=((1,0),(-1,0),(0,1),(0,-1))
CENTER=(1738,301);R=42;START=(1728,70,300);OLD_ANCHOR=(1534,69,672)
LANDMARK=(1820,130);VIEW=(1820,68,143)
BAFFLES=((1737,294),(1741,309))
NAME='Stormcatch Basin'
def plan(base,surface,guard):
    owner=np.load(surface)['owner'];hi,cap,water,*_=actual_surface(base);occ=hi!=-999
    l,n=label(binary_fill_holes(occ)&~occ);counts=np.bincount(l.ravel());counts[0]=0;H=l==np.argmax(counts)
    need(int(H.sum())==150537 and np.all(owner[H]==2),'wrong actual largest wholly Zapdos enclosed native void')
    jj,ii=np.nonzero(H);x0,z0=ii.min()-10,jj.min()-10;x1,z1=ii.max()+11,jj.max()+11
    H=H[z0:z1,x0:x1];old=hi[z0:z1,x0:x1].copy();own=owner[z0:z1,x0:x1];X,Z=np.meshgrid(np.arange(x0,x1)+X0,np.arange(z0,z1)+Z0)
    Xs,Zs=int(X[0,0]),int(Z[0,0]);need(not any((x,z)in guard for x,z in zip(X[H],Z[H])),'protected raw column in new basin')
    gate=H&binary_dilation(~H&(old!=-999))&(Z>=296)&(Z<=306)&(X>=1735)&(X<=1745)
    rim={}
    for j,i in zip(*np.nonzero(gate)):
        for a,b in D4:
            if not H[j+b,i+a]and old[j+b,i+a]!=-999:rim[i+a,j+b]=int(old[j+b,i+a])
    need(int(gate.sum())==11 and len(rim)==11 and set(rim.values())=={73},'actual broad gate/rim scope differs')
    ramp=old.copy()
    for (i,j),y in rim.items():
        for a in range(-7,1):
            for b in range(-5,6):
                if old[j+b,i+a]!=-999:ramp[j+b,i+a]=max(ramp[j+b,i+a],y-abs(a)-abs(b))
    raised=(ramp>old)&(old!=-999);need(int(raised.sum())==34 and int((ramp[raised]-old[raised]).sum())==62,'actual graded ramp differs')
    need(not any((int(x),int(z))in guard for x,z in zip(X[raised],Z[raised])),'graded ramp touches prior raw guards')
    pin=np.full(H.shape,-999,np.int16)
    for j,i in zip(*np.nonzero(gate)):
        hs=[ramp[j+b,i+a]for a,b in D4 if not H[j+b,i+a]and old[j+b,i+a]!=-999];pin[j,i]=max(hs)-1
    dist,ind=distance_transform_edt(H,return_indices=True);near=old[ind[0],ind[1]].astype(np.float32)
    channel=X-(1900+30*np.sin((Z+50)/95)+22*np.sin((Z-110)/57))
    baseY=63+4*np.sin(X/77+Z/90)+3*np.cos(Z/59-X/127)-7*np.exp(-(channel/22)**2)+9*np.exp(-((X-2040)/67)**2-((Z-80)/140)**2)
    natural=np.rint(baseY+np.maximum(0,near-baseY-8)*np.exp(-dist/50)).astype(np.int16);natural[~H]=-999
    boundary=H&binary_dilation(~H&(old!=-999));nearMin=minimum_filter(np.where(old!=-999,old,300),size=3,mode='constant',cval=300)
    natural[boundary&~gate]=np.minimum(natural[boundary&~gate],nearMin[boundary&~gate]-5);natural[gate]=pin[gate]
    with TemporaryDirectory(prefix='origins-stormcatch-grade-')as td:
        stem=td+'/g';helper=td+'/helper';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(Path(__file__).with_name('MacroTerrainGrid.cpp')),'-o',helper],check=True)
        for k,v,dt in [('foot',H,np.uint8),('seed',gate,np.uint8),('height',natural,'<i2'),('basin',H,np.uint8),('barrier',np.zeros_like(H),np.uint8),('pin',pin,'<i2')]:np.ascontiguousarray(v,dtype=dt).tofile(stem+'.'+k)
        subprocess.run([helper,'grade',str(H.shape[0]),str(H.shape[1]),stem],check=True)
        T=np.fromfile(stem+'.graded',dtype='<i2').reshape(H.shape);reach=np.fromfile(stem+'.reachable',np.uint8).reshape(H.shape)
    need(int(reach.sum())==150537 and (int(T[H].min()),int(T[H].max()))==(54,144),'wrong full actual prospective grade')
    extra={}
    for j,i in zip(*np.nonzero(raised)):
        x,z=int(X[j,i]),int(Z[j,i]);Y=int(ramp[j,i]);y0=int(old[j,i])
        for y in range(y0+1,Y+1):extra[x,y,z]='minecraft:andesite' if y==Y else 'minecraft:tuff'
    # Rooted stone retaining shoulders stop accidental lateral access to
    # previously unreachable old raised perimeter beyond the broad gateway.
    for x,z in BAFFLES:
        need(int(old[z-Zs,x-Xs])==73 and (x,z)not in guard,'old baffle root differs')
        for y in range(74,79):extra[x,y,z]='minecraft:'+('tuff_bricks' if y<77 else 'polished_tuff' if y==77 else 'copper_block')
    def top(x,z):
        i,j=x-Xs,z-Zs;need(0<=i<H.shape[1] and 0<=j<H.shape[0] and H[j,i],'new landmark outside basin');return int(T[j,i])
    def put(x,y,z,m):
        need(y>top(x,z)and (x,y,z)not in extra,'new structure collision or unrooted under-surface placement');extra[x,y,z]='minecraft:'+m
    # Siltwatch Gauge House: asymmetric abandoned stormwater measuring
    # platform. Long buttressed foundation, distinct broken copper gauge
    # tower and an open southern courtyard, not an active quest dispenser.
    lx,lz=LANDMARK
    for x in range(lx-9,lx+10):
        for z in (lz-6,lz-5):
            Y=top(x,z);H0=2 if x>=lx+4 else 3 if x%4 else 4
            if x in (lx-2,lx-1):continue
            for y in range(Y+1,Y+H0+1):put(x,y,z,'tuff_bricks' if y<Y+H0 else 'polished_tuff')
    for dx,dz,H0 in [(-8,-4,4),(-5,-4,3),(4,-4,4),(8,-4,5),(-8,3,2),(9,4,3)]:
        x,z=lx+dx,lz+dz;Y=top(x,z)
        for y in range(Y+1,Y+H0+1):put(x,y,z,'stone_bricks' if y<Y+H0 else 'andesite')
    # Reconstruction-resistant vertical copper water gauge and broken tower
    # with asymmetric shoulders, physically supported native blocks.
    for x in range(lx+5,lx+9):
        for z in range(lz,lz+4):
            Y=top(x,z)
            for y in range(Y+1,Y+3):put(x,y,z,'stone_bricks' if y==Y+1 else 'polished_tuff')
    for x,z,H0 in [(lx+6,lz+1,9),(lx+7,lz+1,8),(lx+6,lz+2,8),(lx+7,lz+2,6)]:
        Y=top(x,z)
        for y in range(Y+3,Y+H0+1):
            m='copper_block' if x==lx+6 and z==lz+2 and y in (Y+4,Y+5,Y+6) else 'calcite' if y==Y+H0 else 'tuff_bricks'
            put(x,y,z,m)
    # Sparse, grouped native broadleaf woodland follows actual drained banks.
    # Each tree individually checked against true authored height and signed
    # footprint, not a repeated grid of generic floating props.
    trees=[]
    centers=[(1813,157),(1853,95),(1870,-22),(1828,12),(1924,158),(2029,84),(1795,253),(1830,287),(1883,-184),(2057,174)]
    shape=[(-8,-4,13),(-2,-9,7),(6,-3,29),(2,7,16),(-7,8,41),(10,8,22)]
    for a,b in centers:
        for dx,dz,var in shape:
            x,z=a+dx,b+dz
            if not (0<=x-Xs<H.shape[1] and 0<=z-Zs<H.shape[0] and H[z-Zs,x-Xs]):continue
            Y=top(x,z);blocks=tree('oak',x,Y,z,var)
            if not all(0<=xx-Xs<H.shape[1] and 0<=zz-Zs<H.shape[0] and H[zz-Zs,xx-Xs]and yy>int(T[zz-Zs,xx-Xs])and p not in extra for p in blocks for xx,yy,zz in (p,)):continue
            extra.update(blocks);trees.append((x,Y,z,var))
    need(len(trees)>=24,'too few actual rooted watershed trees')
    links=[]
    for j,i in zip(*np.nonzero(boundary)):
        for a,b in D4:
            if not H[j+b,i+a]and old[j+b,i+a]!=-999 and abs(int(T[j,i])-int(ramp[j+b,i+a]))<=1:
                links.append(((int(X[j,i]),int(T[j,i])+1,int(Z[j,i])),(int(X[j+b,i+a]),int(ramp[j+b,i+a])+1,int(Z[j+b,i+a]))))
    need(len(links)==14 and all(296<=a[2]<=306 for a,b in links),'new floor top contact outside selected gate')
    return H,T,old,ramp,Xs,Zs,extra,trees,links
def terrain(x,y,z,Y):
    # Actual dry seasonal alluvial channel and broad moss banks.
    ch=x-(1900+30*sin((z+50)/95)+22*sin((z-110)/57));d=Y-y;phase=sin(x*.043+z*.036)+.45*cos(z*.064-x*.029)
    if d==0:
        if abs(ch)<11+3*sin(z*.047):return 'minecraft:clay'
        if abs(ch)<26 or phase>.08:return 'minecraft:moss_block'
        return 'minecraft:andesite' if phase<-.7 else 'minecraft:tuff'
    if d<=3:return 'minecraft:clay' if abs(ch)<15 else 'minecraft:tuff' if phase>.2 else 'minecraft:andesite'
    return 'minecraft:stone'
def extras_for_chunk(extra,cx,cz):
    return {(x%16,y,z%16):m for (x,y,z),m in extra.items()if x//16==cx and z//16==cz}
def state(m):
    if m=='minecraft:oak_leaves':return {'Name':m,'Properties':{'distance':'7','persistent':'true','waterlogged':'false'}}
    return {'Name':m}
def localproof(raw,after):
    a,b=native_dry_graph(solids(raw)),native_dry_graph(solids(after));d,e=distances(a,START),distances(b,START)
    terminals=sorted(p for p in d if abs(p[0]-CENTER[0])==R or abs(p[2]-CENTER[1])==R)
    need(len(d)==3881 and len(terminals)==183 and len(set(d)-set(e))==34,'old local reach/ramp scope differs')
    newOld=(set(e)&set(a))-set(d)
    need(len(newOld)==18 and all(abs(p[0]-CENTER[0])<R and abs(p[2]-CENTER[1])<R for p in newOld),'old unreachable ridge escapes intended gate')
    need(all(e[p]==v for p,v in d.items()if p in e),'prior stable old stance distance changed from local entrance')
    for p in terminals:
        x,y=distances(a,p),distances(b,p);need(all(x.get(q)==y.get(q)for q in terminals),'old exact local boundary pair distance changed')
    return {'actualPriorDryStances':len(d),'actualNewLocalDryStances':len(e),'oldNonprotectedRampStancesRemapped':34,'oldPreviouslyUnreachableGateRimStances':18,'oldBoundaryTerminalCount':183,'oldOrderedBoundaryPairsExact':183**2}
def build(base,surface,guards,topo,out):
    need((h(base.read_bytes()),h(surface.read_bytes()))==(BASE,SURFACE),'wrong exact current world or signed owner raster')
    g=guard_data(guards,topo);H,T,O,ramp,X,Z,extra,trees,links=plan(base,surface,g)
    # Chunk-index jobs are bounded; no enormous all-map native cell dict.
    jobs=defaultdict(lambda:defaultdict(list));byextra=defaultdict(dict)
    for j,i in zip(*np.nonzero(H)):
        x,z=X+int(i),Z+int(j);jobs[region(x//16,z//16)][x//16%32+32*(z//16%32)].append((x,z,int(T[j,i])))
    for (x,y,z),m in extra.items():
        n=region(x//16,z//16);idx=x//16%32+32*(z//16%32);byextra[n,idx][x%16,y,z%16]=m;jobs[n].setdefault(idx,[])
    proof={};total=0;newchunks=0;oldstates=0
    with ZipFile(base)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];need(set(jobs)<=set(rows),'enclosed basin should not add unrelated regions')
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
                    for y in range(Y-19,Y+1):added[x%16,y,z%16]=terrain(x,y,z,Y)
                e=byextra.get((n,idx),{})
                need(not added.keys()&e.keys(),'landmark intersects authored ground');added.update(e)
                need(not added.keys()&before.keys(),'actual prior native occupied voxel overwritten')
                need(not {q[::2]for q in before}&{(x%16,z%16)for x,z,Y in cols},'new enclosed basin overwrites old column')
                after=before|added;wopts={k:v for k,v in opts.items()if k!='extra_dry'};p[idx]=encode(chunk_nbt(cx,cz,after,**wopts))
                native=raw_states(p[idx]);need(native.keys()-raw.keys()==added.keys()and all(native[q]==v for q,v in raw.items())and all(native[q]==state(v)for q,v in added.items()),'actual raw native state/extent differs')
                count+=len(added);witness+=len(raw)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in op.items()if i not in jobs[n]),'unrelated packet/header altered')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;rows[n]['chunks']+=len(new);zip_item(dst,n,rr);total+=count;newchunks+=len(new);oldstates+=witness
            proof[n]={'changedPackets':sorted(jobs[n]),'newPackets':new,'addedNativeBlocks':count,'exactOldRawStates':witness,'sourceRegion':h(orig),'targetRegion':h(rr)}
            print(n,'native added',total,'new chunks',newchunks,flush=True,file=sys.stderr)
        meta['dry_blocks']+=total;meta['terrain_chunks']+=newchunks
        record={'schema':'origins/stormcatch-basin-native-review/1','base':BASE,'name':NAME,'realm':'Zapdos','lore':'Seasonal stormwater catchment below the artificial old watershed rim; clay silt channel, moss banks, rooted oak groves and abandoned Siltwatch Gauge House. Dry season, no new source water or resource authority.','actualNewTerrainColumns':int(H.sum()),'actualNativeAddedBlocks':total,'actualNativeNewChunks':newchunks,'actualOldRawStatesExactInChangedPackets':oldstates,'actualNewDryHeightRange':[54,144],'actualGateNewToOldContacts':links,'actualGateRampColumns':34,'actualGateRampBlocks':62,'actualGateRetainingShoulderBlocks':10,'actualTreeRoots':trees,'actualSiltwatchGaugeHouseCenterXZ':LANDMARK,'actualStructureAndVegetationExtraBlocks':len(extra)-72,'actualNoSourceWaterAdded':True,'regions':proof,'nativeActivation':False,'nativeSpawnApproved':False,'newPaidResourceAuthority':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['stormcatchBasin']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual rooted Stormcatch Basin and native Siltwatch Gauge House. No gameplay or authority.\n')
    # Actual native independent readback, full mapped gate and bounded
    # old route boundary proof. Large basin interior route is separately
    # traced to its main authored landmark on actual native states.
    with ZipFile(out)as a:
        newlocal=wide(a,*CENTER,R);local=localproof(oldlocal,newlocal)
        district=wide(a,1785,220,120);ng=native_dry_graph(solids(district));d=distances(ng,START)
        need(VIEW in d,'authored main basin landmark not actually reachable from old approach')
        # Actual largest new basin has all cardinal grades <=1; local native
        # landmark must not be blocked by its own structures or trees.
        target=(F(2*(LANDMARK[0]+6)+1,2),F(76),F(2*(LANDMARK[1]+2)+1,2))
        result={'actualNativeGateLocalTopology':local,'actualNativeGateToLandmarkDrySteps':d[VIEW],'actualNativeLandmarkViewFeet':VIEW,'actualLandmarkSightRayObstruction':ray(solids(district),eye(VIEW),target),'actualBoundedBasinConnectedStances':len(d)}
    return {'archive':h(out.read_bytes()),**record,**result}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('base','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
