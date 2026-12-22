"""Hand-authored Dwebble cave apron on a rooted Moltres macro escarpment. OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='654101c2306abc00f32a5e28db9e0a7a43e2f22692ce84063c2eeaa02dd2f907'
TOP='16e52906cb1ff6fb9d3d0e52f854d9a5fd65de59ac6eb06afec9e83ff7b0d82e'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
# Long entrance rising above a native 96Y apron; irregular chamber
# follows the existing slope; no prefab arch or artificial floor slab.
TUNNEL_ROWS=((-1699,1905,1906),(-1700,1905,1906),(-1701,1904,1906),(-1702,1904,1906),(-1703,1904,1906),(-1704,1904,1906),(-1705,1904,1907),(-1706,1904,1907),(-1707,1903,1908),(-1708,1903,1908),(-1709,1902,1908),(-1710,1902,1909),(-1711,1902,1909),(-1712,1903,1908),(-1713,1903,1907),(-1714,1904,1906))
FLOOR=96
FOOT=frozenset((x,z) for x,a,b in TUNNEL_ROWS for z in range(a,b+1))
BED=(-1710,97,1905);OBSERVER=(-1705,97,1905);EXIT=(-1698,97,1905)
D4=((1,0),(-1,0),(0,1),(0,-1))
def build(base,old,raster,relief,out):
    need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact cave source');a=np.load(raster);T=a['height'];X,Z=map(int,a['offset']);q=np.load(relief);B=q['bottom'];bX,bZ=map(int,q['offset']);edits={};openRoof=set();roof=set()
    for x,z in sorted(FOOT):
        t=int(T[z-Z,x-X]);bottom=int(B[z-bZ,x-bX]);need(bottom<=FLOOR<=t,'cave floor outside actual native rooted core')
        ceiling=99 if x>=-1706 else 100 if (x+z)%5 else 99
        for y in range(FLOOR+1,min(t,ceiling)+1):edits[x,y,z]=None
        if t<=ceiling:openRoof.add((x,z))
        else:roof.add((x,z));edits[x,ceiling+1,z]='minecraft:basalt' if (x+z)%4<2 else 'minecraft:blackstone'
        edits[x,FLOOR,z]='minecraft:tuff' if (x+2*z)%5<3 else 'minecraft:basalt'
        for dx,dz in D4:
            nx,nz=x+dx,z+dz
            if (nx,nz) in FOOT:continue
            nt=int(T[nz-Z,nx-X]);nb=int(B[nz-bZ,nx-bX])
            for y in range(97,min(nt,99)+1):
                if nb<=y and (x+z+y)%3:edits[nx,y,nz]='minecraft:blackstone' if (x+z)%3 else 'minecraft:basalt'
    # Low weathered rock fragments as real side material, not resource nodes.
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),m in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
    count=Counter();proof={}
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n)
            if n not in by:zip_item(dst,n,orig);continue
            p=records(orig);oldp=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
            for i,j in by[n].items():
                need(i in p and i not in oldp,'cave overlaps prior mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}));after=dict(before)
                for k,m in j.items():
                    need(k in before,'cave edit outside rooted core')
                    if m is None:del after[k];local['dryRemoved']+=1
                    elif m!=before[k]:after[k]=m;local['dryMaterialChanged']+=1
                pack[i]=encode(chunk_nbt(cx,cz,after));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'unexpected cave native difference')
            raw=rebuild(orig,pack);need(records(raw)==pack,'native cave packet roundtrip');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']-=local['dryRemoved'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),**local};count.update(local)
        meta['dry_blocks']-=count['dryRemoved'];rec={'schema':'origins/macro-cinder-cave/1','base':BASE,'name':'Scoria Burrow','candidateRoot':'F069','candidateLevel':5,'caveFootColumns':len(FOOT),'openEntranceColumns':len(openRoof),'roofedColumns':len(roof),'bed':BED,'observer':OBSERVER,'exit':EXIT,'regions':proof,'changes':dict(count),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroCinderCave']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF Scoria Burrow natural macro cave; not a spawn approval.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
