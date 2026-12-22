"""V5 hand-sited rooted natural silhouette features on verified broad shoulder only."""
from argparse import ArgumentParser
from collections import defaultdict,deque,Counter
from pathlib import Path
from zipfile import ZipFile
import json,sys
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/p) for p in ('','qa','platform','wildlife/renewable_population','moltres','zapdos','articuno')]+[str(H)]
from mid_corridor_graded_entrances import OLD,local,SITES,opts,region,h,need,D4,D8,FLORA,chunk_nbt,encode,rebuild,zip_item,records,payload,parse_chunk,raw_states
BASE='16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889'
# All positions selected after actual 9x9 native survey; not sampled
# noise. Three Articuno forms and three wind-bent Zapdos forms are
# deliberately individually proportioned; two Moltres dike fragments.
TREE_SITES={'articuno':[(-2025,-1373,15,1),(-2018,-1347,12,-1),(-2011,-1375,11,1),(-2009,-1341,14,-1)],
            'zapdos':[(2250,437,15,-1),(2256,461,12,-1),(2242,432,13,-1),(2238,467,16,-1)]}
ROCK_SITES=[(-2110,1430,1),(-2110,1460,2),(-2123,1438,3)]
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def tree(r,site,native,old):
    x,z,ht,lean=site;b=max(native[x,z]);T={};trunk='minecraft:spruce_log';leaf='minecraft:spruce_leaves'
    def place(X,Y,Z,m):
        p=X,Y,Z
        if (X,Z) in old or (X,Z) not in native or Y<=max(native[X,Z]):return
        if T.get(p)!=trunk:T[p]=m
    # Axis-y stock log only; elbow blocks remain genuinely face joined.
    shift=0
    for i in range(1,ht+1):
        y=b+i
        if i in (5,9,13):place(x+shift+lean,y,z,trunk);shift+=lean
        place(x+shift,y,z,trunk)
        if i in (5,9,13):place(x+shift-lean,y,z,trunk)
    tip=x+shift
    # Individual irregular radial boughs, each hand-stated. Articuno
    # forms have a broad lower skirt and sparse high wind sculpting;
    # Zapdos forms have stronger one-sided cantilever and flatter upper crown.
    bands=((-9,3,2),(-8,4,3),(-7,3,3),(-5,3,2),(-4,3,3),(-2,2,2),(-1,2,1),(0,1,1),(1,1,1)) if r=='articuno' else ((-8,3,3),(-7,4,3),(-6,4,4),(-4,4,3),(-3,3,3),(-2,3,2),(-1,2,2),(0,2,1),(1,1,1))
    for j,rx,rz in bands:
        y=b+ht+j;center=tip-(lean if j<-5 else 0);center+=lean if r=='zapdos' and j>=-4 else 0
        for A in range(-rx,rx+1):
            for B in range(-rz,rz+1):
                if (A/rx)**2+(B/rz)**2>1.15:continue
                # Larger contiguous leaves and hand-staggered outer gaps.
                if abs(A)+abs(B)>=rx+rz-2 and (A+2*B+j+ht)%4==0:continue
                place(center+A,y,z+B,leaf)
    branches=((-6,lean*3,1),(-5,-lean*2,-1),(-3,lean*3,-1),(-2,0,2))
    for j,dx,dz in branches:
        Y=b+ht+j
        for i in range(1,abs(dx)+1):place(tip+(1 if dx>0 else -1)*i,Y,z,trunk)
        if dz:
            for i in range(1,abs(dz)+1):place(tip+dx,Y,z+(1 if dz>0 else -1)*i,trunk)
    root=x,b+1,z;need(T.get(root)==trunk,'actual new tree trunk missing root');seen={root};q=deque([root])
    while q:
        p=q.popleft()
        for dx,dy,dz in D6:
            n=p[0]+dx,p[1]+dy,p[2]+dz
            if n in T and n not in seen:seen.add(n);q.append(n)
    T={p:T[p] for p in seen};need(len(T)>90,'actual tree sparse or unrooted')
    return T,{'root':[x,b,z],'variantHeight':ht,'bends':lean,'solidRootedCells':len(T),'nativeMaterials':dict(Counter(T.values()))}
def rocks(site,native,old):
    x,z,v=site;R={}
    # Individually drawn broken column profile with one lopsided column
    # shoulder and low chips. The high core is inaccessible dry top,
    # low chips and the distinct silhouette sit on actual bedrock.
    patterns=(
      ((-3,-1,0),(-2,-1,2),(-1,-2,2),(-1,-1,6),(0,-1,8),(1,-1,7),(2,-1,5),(-1,0,7),(0,0,10),(1,0,8),(2,0,6),(0,1,7),(1,1,6),(2,1,4),(-2,1,1),(3,2,1)),
      ((-3,0,1),(-2,0,3),(-1,-1,6),(0,-2,6),(0,-1,8),(1,-1,9),(-1,0,7),(0,0,10),(1,0,9),(2,0,7),(-1,1,5),(0,1,7),(1,1,6),(2,1,5),(3,1,1),(0,3,1)),
      ((-3,-1,1),(-2,-1,2),(-1,-1,5),(0,-2,6),(0,-1,7),(1,-1,6),(-1,0,6),(0,0,9),(1,0,8),(2,0,6),(-1,1,4),(0,1,6),(1,1,5),(2,1,4),(3,2,1),(-2,2,1)))
    for dx,dz,ht in patterns[v-1]:
        X,Z=x+dx,z+dz
        need((X,Z) in native and (X,Z) not in old,'rock extends outside new actual ground')
        b=max(native[X,Z])
        # Taller cores use absolute height controlled from every
        # adjacent actual floor, so not an isolated floating spear.
        for i in range(1,ht+1):
            k='blackstone' if i<=2 and v!=2 else 'basalt' if i<ht or (dx+dz)%2 else 'smooth_basalt'
            R[X,b+i,Z]='minecraft:'+k
    return R,{'site':[x,z],'pattern':v,'rootedAddedCells':len(R),'nativeMaterials':dict(Counter(R.values()))}
def build(old,base,out):
    need((h(old.read_bytes()),h(base.read_bytes()))==(OLD,BASE),'wrong exact broad V4/original source')
    with ZipFile(old) as a,ZipFile(base) as b:
        meta=json.loads(b.read('geometry-receipt.json'));rows=meta['regions'];by=defaultdict(lambda:defaultdict(dict));rp={}
        for r,c in SITES.items():
            x,_,z=c['eye'];bbox=(x-90,x+90,z-50,z+50);o,n=local(a,bbox),local(b,bbox);allNew={};review=[]
            sites=TREE_SITES[r] if r in TREE_SITES else ROCK_SITES
            for site in sites:
                cells,rec=tree(r,site,n,o) if r in TREE_SITES else rocks(site,n,o)
                need(not(cells.keys()&allNew.keys()),'native silhouette feature overlap');allNew.update(cells);review.append(rec)
            for (X,Y,Z),m in allNew.items():
                cx,cz=X//16,Z//16;by[region(cx,cz)][cx%32+32*(cz%32)][X%16,Y,Z%16]=m
            rp[r]={'features':review,'addedCells':len(allNew),'nativeMaterials':dict(Counter(allNew.values()))}
        changed={};total=0;proof={}
        for n,chunks in sorted(by.items()):
            raw=b.read(n);prior=records(raw);oldpack=records(a.read(n));later=dict(prior);rx,rz=map(int,n[9:-4].split('.'));count=witness=0
            for idx,delta in sorted(chunks.items()):
                cx,cz=rx*32+idx%32,rz*32+idx//32;options=opts(cx,cz);p=prior[idx];before=parse_chunk(payload(p),cx,cz,**options)
                immutable=raw_states(oldpack[idx]) if idx in oldpack else {};need(not({q[::2] for q in immutable}&{q[::2] for q in delta}),'V5 overlaps old native column');need(not(before.keys()&delta.keys()),'V5 native addition collision');after=before|delta
                chosen=dict(options);chosen.pop('extra_dry');data=chunk_nbt(cx,cz,after,**chosen);later[idx]=encode(data)
                need(parse_chunk(data,cx,cz,**options)==after,'native V5 readback mismatch');ra=raw_states(p);rb=raw_states(later[idx]);need(all(rb.get(q)==v for q,v in ra.items()),'existing V4 raw state changed');witness+=len(immutable);count+=len(delta)
            updated=rebuild(raw,later);need(records(updated)==later,'V5 packet table mismatch');rows[n].update(sha256=h(updated),dry_blocks=rows[n]['dry_blocks']+count);total+=count;changed[n]=updated
            proof[n]={'changedPackets':sorted(chunks),'addedCells':count,'oldRawStatesExact':witness,'oldRegionSha256':h(raw),'newRegionSha256':h(updated)}
        meta['dry_blocks']+=total;rec={'schema':'origins/mid-corridor-silhouette-features/5','base':BASE,'originalSource':OLD,'realms':rp,'regions':proof,'addedNewDryCells':total,'oldOriginalCellsEdited':0,'newRuntimeSites':0,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False};meta['composition']['midCorridorSilhouetteFeatures']=rec
        with ZipFile(out,'x') as dest:
            for n,row in sorted(rows.items()):
                v=changed.get(n)
                if v is None:v=b.read(n)
                need(h(v)==row['sha256'],'V5 region digest differs');zip_item(dest,n,v)
            zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF broad corridor natural silhouettes, no runtime.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','base','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
