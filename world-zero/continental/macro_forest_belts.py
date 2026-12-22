"""Native broad ecological forest belts with hand-shaped species silhouettes, OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np,math
from scipy.ndimage import distance_transform_edt,maximum_filter,minimum_filter
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='3b428215d34a536361104fa59670115265d1e26c3139850e605e005e490d1afe'
TOP='df4a20625a4185ba7e5b8f544833a66e0e20186bbf80db1fb5219283f6e76e8f'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
# Hand-selected patches/lobes, not uniform coverage or repeated grid.
GROVES={
 'articuno': [('Lower Rimewood Forest',-1244,-1435,210,160,440),('Moraine Windward Pines',-2223,-765,190,145,340),('Whiteout Timberline',-1782,-2425,155,120,240)],
 'zapdos': [('Galescar Broadleaf Belt',1320,-890,220,165,440),('Reedglass Lowland Forest',1661,63,205,145,360),('Thunderhead Stormwood',1843,-1480,190,145,320)],
 'moltres': [('Ashford Acacia Woodland',-1046,1041,210,150,360),('Blackglass Cinderwood',-2084,1899,180,140,300),('Kilnward Drywood Belt',-1099,1599,200,150,320)]
}
FORBIDDEN=[(-2321,-1460,23),(-1551,-2611,23),(880,438,23),(-971,806,23),(-1306,496,23),(-1705,1905,28),(-1399,548,28)]
def tree(kind,x,y,z,var):
    """Individually scaled silhouette families; tree branches are connected
    stem/leaf voxels, persistent native canopy. Ground height=y."""
    log='minecraft:'+kind+'_log';leaf='minecraft:'+kind+'_leaves';b={}
    if kind=='spruce':
        H=8+var%5
        for q in range(1,H+1):b[x,y+q,z]=log
        for q in range(4,H+3):
            d=H+1-q;r=0 if d<0 else 1 if d<=1 else 2 if d<=4 else 3 if d<=7 else 2
            if q%3==var%3 and r>1:r-=1
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    if abs(dx)+abs(dz)>r+int(r>1):continue
                    if r>1 and (dx*3+dz*5+q+var)%11==0 and (abs(dx)==r or abs(dz)==r):continue
                    b.setdefault((x+dx,y+q,z+dz),leaf)
    elif kind=='oak':
        H=7+var%4
        for q in range(1,H+1):b[x,y+q,z]=log
        sx=(-1 if var%2 else 1);sz=(-1 if var%3 else 1)
        for q,r in ((H-3,2),(H-2,3),(H-1,4),(H,4),(H+1,3),(H+2,2)):
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    if (dx-sx*.35)**2+(dz-sz*.4)**2>(r+.05)**2:continue
                    if r>=3 and (dx*7+dz*13+q+var)%17==0 and abs(dx)+abs(dz)>r:continue
                    b.setdefault((x+dx,y+q,z+dz),leaf)
    else:
        H=6+var%3;sx=1 if var%2 else -1;sz=1 if var%3 else -1
        for q in range(1,H+1):
            shift=max(0,(q-3)//2);b[x+sx*shift,y+q,z]=log
            if shift and (q-3)%2==0:b[x+sx*(shift-1),y+q,z]=log
        cx=x+sx*((H-3)//2)
        for q,rx,rz in ((H-1,3,2),(H,5,3),(H+1,4,3),(H+2,2,2)):
            for dx in range(-rx,rx+1):
                for dz in range(-rz,rz+1):
                    if dx*dx/(rx*rx)+dz*dz/(rz*rz)>1.1:continue
                    if (dx*5+dz*11+var+q)%13==0 and abs(dx)+abs(dz)>4:continue
                    b.setdefault((cx+dx,y+q,z+dz+sz*(1 if q>=H else 0)),leaf)
    return b
def plan(relief,old,raster):
    actual=np.load(raster);AT=actual['height'];AX,AZ=map(int,actual['offset'])
    oldChunks=set()
    with ZipFile(old) as z:
        for n in z.namelist():
            if not n.startswith('region/'):continue
            rx,rz=map(int,n[9:-4].split('.'));oldChunks.update((rx*32+i%32,rz*32+i//32) for i in records(z.read(n)))
    result={};trees=[];cells={};occupied=set();roots=set()
    P=json.loads((relief/'Macro-Relief-Plan.json').read_bytes())
    for realm,groves in GROVES.items():
        d=np.load(relief/(realm+'.npz'));T=d['height'];f=d['reachable'];B=d['basin'];X,Z=map(int,d['offset']);markers=[tuple(g['newExplorationFeet']) for g in P['realms'][realm]['gates'] if 'newExplorationFeet' in g];gates=[tuple(g['center']) for g in P['realms'][realm]['gates']];kind={'articuno':'spruce','zapdos':'oak','moltres':'acacia'}[realm]
        for index,(name,cx,cz,rx,rz,target) in enumerate(groves):
            rng=np.random.default_rng(93471+index+100*list(GROVES).index(realm));made=0;points=[];tries=0
            while made<target and tries<target*180:
                tries+=1;dx,dz=rng.uniform(-1,1,2);# irregular lobes and central clearings
                if dx*dx+dz*dz>1 or (dx-.18)**2+(dz+.23)**2<.045 or .65*np.sin(dx*8)+.7*np.cos(dz*7+dx)<-.95:continue
                x,z=round(cx+dx*rx),round(cz+dz*rz);a,b=x-X,z-Z
                if not (8<=a<T.shape[1]-8 and 8<=b<T.shape[0]-8 and f[b,a]):continue
                if any((x-u)**2+(z-v)**2<r*r for u,v,r in FORBIDDEN):continue
                if any((x-u)**2+(z-v)**2<115**2 for u,_,v in markers) or any((x-u)**2+(z-v)**2<120**2 for u,v in gates):continue
                if any((x+u,z+v) in roots for u in range(-7,8) for v in range(-7,8)):continue
                Y=int(T[b,a]);var=int(rng.integers(0,99));shape=tree(kind,x,Y,z,var);valid=True
                for (xx,yy,zz),m in shape.items():
                    aa,bb=xx-X,zz-Z
                    if not f[bb,aa] or B[bb,aa]!=B[b,a] or (xx//16,zz//16) in oldChunks or (xx,yy,zz) in cells or AT[zz-AZ,xx-AX]!=T[bb,aa]:valid=False;break
                    tt=int(T[bb,aa])
                    if yy<=tt or (xx,zz)!=(x,z) and yy<tt+4:valid=False;break
                if not valid:continue
                # No non-root canopy/branch can obstruct two-block headroom.
                roots.add((x,z));cells.update(shape);points.append([x,Y,z]);trees.append({'realm':realm,'grove':name,'kind':kind,'root':[x,Y,z],'shapeVariant':var,'blocks':len(shape),'basin':int(B[b,a])});made+=1
            result[name]={'realm':realm,'trees':made,'requested':target,'centerXZ':[cx,cz],'radiusXZ':[rx,rz],'roots':points};print(name,made,target,flush=True,file=sys.stderr)
    return cells,trees,result
def build(base,old,relief,raster,out):
    need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact forest belt source');cells,trees,groves=plan(relief,old,raster);need(len(trees)>2200,'not enough actual trees in macro habitat');by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),m in cells.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
    per={};count=Counter()
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n)
            if n not in by:zip_item(dst,n,orig);continue
            p=records(orig);oldp=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
            for i,j in by[n].items():
                need(i in p and i not in oldp,'woodland touches prior mixed native packet');cx,cz=rx*32+i%32,rz*32+i//32;before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),macro_habitat_sources=True,moltres_cool_sources=True,macro_woodland=True,wetland_plants=True,cook_plants=True);need(not before.keys()&j.keys(),'woodland overwrites actual native solid');after=before|j;pack[i]=encode(chunk_nbt(cx,cz,after,macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,wetland_plants=True,cook_plants=True));u,v=raw_states(p[i]),raw_states(pack[i]);need(all(v.get(k)==m for k,m in u.items()) and len(v)-len(u)==len(j),'woodland prior native state changed');local.update(j.values())
            raw=rebuild(orig,pack);need(records(raw)==pack,'native woodland region roundtrip');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=sum(local.values());zip_item(dst,n,raw);per[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),'newNativeBlocks':sum(local.values())};count.update(local)
        meta['dry_blocks']+=sum(count.values());rec={'schema':'origins/macro-forest-belts/1','base':BASE,'groves':groves,'trees':trees,'regions':per,'nativeAddedBlocks':sum(count.values()),'materials':dict(count),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroForestBelts']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual macro woodland stands, no gathering or runtime activation.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','old','relief','raster','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
