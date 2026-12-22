"""Actual realm-specific native forest understory; no new solid collision."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from collections import Counter,defaultdict
import json,sys,numpy as np,math
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='a9ec28ad36d98a1839e73c754c6046ab36180d7b0de70f6714b9332912a8ec31'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
TOP='682e337ad44b367508d42a771d9fd5b4e20f6b8fe9fe14886c2e0097e73c55eb'
FLORA={'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}
def plan(base,old,relief):
    op=set()
    with ZipFile(old) as z:
        for n in z.namelist():
            if not n.startswith('region/'):continue
            rx,rz=map(int,n[9:-4].split('.'));op.update((rx*32+i%32,rz*32+i//32) for i in records(z.read(n)))
    with ZipFile(base) as z:trees=json.loads(z.read('geometry-receipt.json'))['composition']['macroForestBelts']['trees']
    data={r:{k:v for k,v in np.load(relief/(r+'.npz')).items()} for r in ('articuno','zapdos','moltres')};jobs={};treeRoots={tuple(t['root'][::2]) for t in trees}
    for i,t in enumerate(trees):
        r=t['realm'];d=data[r];T=d['height'];F=d['reachable'];B=d['basin'];X,Z=map(int,d['offset']);x,y,z=t['root'];rng=np.random.default_rng(64731+i*91);shade=[]
        # windward/lee clustered soil and vegetation around the root, not
        # uniform scattered grass across the entire world.
        angle=float(rng.uniform(0,2*math.pi));target=12 if r=='zapdos' else 8 if r=='articuno' else 9
        for j in range(target*12):
            rad=float(rng.uniform(1.4,5.4));theta=angle+float(rng.normal(0,.85));dx,dz=round(rad*math.cos(theta)),round(rad*math.sin(theta));xx,zz=x+dx,z+dz;a,b=xx-X,zz-Z
            if (xx,zz) in treeRoots or (xx,zz) in jobs or (xx//16,zz//16) in op or not(0<=a<T.shape[1] and 0<=b<T.shape[0]) or not F[b,a] or B[b,a]!=t['basin']:continue
            Y=int(T[b,a]);need(abs(Y-y)<=12,'understory terrain too steep')
            vegetation=None
            if r=='zapdos':
                material='minecraft:moss_block';vegetation='minecraft:fern' if j%3 else 'minecraft:short_grass'
            elif r=='articuno':
                if Y<118 and j%4==0:material='minecraft:moss_block';vegetation='minecraft:fern'
                else:material='minecraft:tuff' if j%3 else 'minecraft:andesite'
            else:
                if j%5==0 and Y<125:material='minecraft:moss_block';vegetation='minecraft:short_grass'
                else:material='minecraft:tuff' if j%3 else 'minecraft:terracotta'
            # Not every soil change gets foliage; broad natural clearings.
            if j%4==0 and r=='zapdos':vegetation=None
            jobs[xx,zz]={'realm':r,'groundY':Y,'soil':material,'plant':vegetation,'treeRoot':[x,y,z]};shade.append((xx,zz))
            if len(shade)>=target:break
    return jobs
def build(base,old,raster,relief,out):
    need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact understory source');jobs=plan(base,old,relief);by=defaultdict(lambda:defaultdict(dict))
    for (x,z),row in jobs.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,z%16]=row
    proof={};count=Counter();realms=defaultdict(Counter);hosts=[]
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n)
            if n not in by:zip_item(dst,n,orig);continue
            p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter();changed=[]
            for i,j in by[n].items():
                need(i in p and i not in op,'understory earlier mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True,'wetland_plants':True,'cook_plants':True};before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),**opts);after=dict(before)
                for (x,z),row in j.items():
                    Y=row['groundY'];root=x,Y,z;plant=x,Y+1,z;r=row['realm']
                    if root not in before or before[root].endswith('_log') or before[root].endswith('_leaves') or before[root] in FLORA|{'minecraft:water'}:continue
                    # Existing native tree leaves or old plant at y+1
                    # stay exact. Only a dry clear ground cap is recolored.
                    if plant in before:continue
                    material=row['soil'];m=row['plant'];oldm=before[root]
                    if oldm!=material:after[root]=material;local['surfaceRecolored']+=1;realms[r]['surfaceRecolored']+=1
                    if m and (x,Y+2,z) not in before:
                        need(after[root]=='minecraft:moss_block','native living flora requires exact moss support');after[plant]=m;local['passableNativeFloraAdded']+=1;realms[r]['passableNativeFloraAdded']+=1;hosts.append({'xyz':[cx*16+x,Y+1,cz*16+z],'material':m,'realm':r,'support':'minecraft:moss_block'})
                if after==before:continue
                pack[i]=encode(chunk_nbt(cx,cz,after,**opts));u,v=raw_states(p[i]),raw_states(pack[i]);need(u.keys()<=v.keys() and all(v[k]['Name'] in FLORA for k in v.keys()-u.keys()),'understory native solid occupancy unexpectedly altered');changed.append(i)
            raw=rebuild(orig,pack) if changed else orig;need(records(raw)==pack,'forest understory native packet roundtrip')
            if changed:
                rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=local['passableNativeFloraAdded'];proof[n]={'packets':sorted(changed),'sourceRegion':h(orig),'targetRegion':h(raw),**local};count.update(local)
            zip_item(dst,n,raw)
        meta['dry_blocks']+=count['passableNativeFloraAdded'];rec={'schema':'origins/macro-forest-understory/1','base':BASE,'regions':proof,'changes':dict(count),'perRealm':{r:dict(v) for r,v in realms.items()},'actualFloraHosts':hosts,'runtimeActivated':False,'paidMaterialAuthority':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroForestUnderstory']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native forest understory; passive decorative vegetation, no stock or harvesting.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
