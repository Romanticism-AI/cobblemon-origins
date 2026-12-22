"""Actual OFF surface geological/ecotone material-only successor, exact full macro chunks."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import collect_chunks,tile,region,records,payload,encode,rebuild,zip_item,h,need
from macro_native_relief_plan import NAMES,PALETTE
from macro_bulk_native_codec import empty_chunk_nbt,EMPTY
from macro_ecotone_surface import fields
from verify_macro_native_raw import decode_exact_new
BASE='cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1'
MACRO='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
def source(relief):
    P=json.loads((relief/'Macro-Relief-Plan.json').read_bytes());data={};new={}
    for r in NAMES:
        p=relief/(r+'.npz');need(h(p.read_bytes())==P['realms'][r]['nativeReliefData'],'wrong exact relief');d={k:v for k,v in np.load(p).items()};data[r]=d;new[r]=dict(d,cap=fields(r,d))
    return data,new
def build(base,macro,old,relief,out):
    need(tuple(h(p.read_bytes()) for p in (base,macro,old))==(BASE,MACRO,OLD),'wrong actual parent')
    a,b=source(relief);chunks=collect_chunks(a);by=defaultdict(dict)
    for (cx,cz),jobs in chunks.items():by[region(cx,cz)][cx%32+32*(cz%32)]=jobs
    count=Counter();receipts={};changes={};total=0
    with ZipFile(base) as z,ZipFile(macro) as m,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(z.read('geometry-receipt.json'));rows=meta['regions'];prior=set(o.namelist())
        for n in sorted(rows):
            orig=z.read(n);pa=records(orig);pm=records(m.read(n)) if n in m.namelist() else {};po=records(o.read(n)) if n in prior else {};pack=dict(pa);rx,rz=map(int,n[9:-4].split('.'));local=0;changed=[]
            for i,jobs in sorted(by.get(n,{}).items()):
                if i in po or pa.get(i)!=pm.get(i) or i not in pa:continue
                T,B,C,S,R=tile(jobs,a);_,_,N,_,_=tile(jobs,b);diff=(C!=N)&(T!=EMPTY)
                if not np.any(diff):continue
                cx,cz=rx*32+i%32,rz*32+i//32
                # exact full macro native packet, not replacement across mixed or inherited state
                oldcount,_,_=decode_exact_new(pa[i],cx,cz,T,B,C,S,R)
                replacement=encode(empty_chunk_nbt(cx,cz,T,B,N,S,R))
                newcount,_,_=decode_exact_new(replacement,cx,cz,T,B,N,S,R);need(oldcount==newcount,'material-only block count differs')
                pack[i]=replacement;num=int(diff.sum());local+=num;changed.append(i)
                for k,j in zip(C[diff],N[diff]):count[(PALETTE[int(k)],PALETTE[int(j)])]+=1
            raw=rebuild(orig,pack) if changed else orig
            if changed:
                need(records(raw)==pack and raw[4096:8192]==orig[4096:8192],'native rebuild differs');rows[n]['sha256']=h(raw);receipts[n]={'packets':changed,'surfaceReplacements':local,'sourceRegion':h(orig),'targetRegion':h(raw)};total+=local
            zip_item(dst,n,raw)
            print(n,local,total,flush=True,file=sys.stderr)
        rec={'schema':'origins/macro-ecotone-materials/1','base':BASE,'macro':MACRO,'changedRegions':receipts,'surfaceReplacements':total,'pairs':{k+' -> '+j:n for (k,j),n in sorted(count.items())},'nativeElevationChanges':0,'nativeSolidOccupancyChanges':0,'oldMixedPacketsChanged':0,'nativeRuntime':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['macroEcotoneMaterials']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF material-only macro landscapes. No gameplay/authority transfer.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','macro','old','relief','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
