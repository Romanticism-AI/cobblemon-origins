"""Actual separate OFF unclaimed neutral Archive landmass native build.
Compared to exact macro V2; preserves signed realm masks and old packets.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from neutral_archive_relief_plan import BASE
from macro_native_landmass_build import collect_chunks,tile,region,records,payload,parse_chunk,chunk_nbt,encode,rebuild,zip_item,raw_states,h,need
from macro_bulk_native_codec import scalar_cells,empty_chunk_nbt,EMPTY
from verify_early_nursery_world_combined import nursery_opts
from compose_early_nursery_world_review import CHANGED
RELIEF='d25b07d5b53b977712e6bafdd0c5b88a25778b4165aa416c7ef7a837146b181e'
COLS=434732;VOLUME=4789222

def build(base,relief,out):
    need(h(base.read_bytes())==BASE,'wrong exact macro V2 parent');p=relief/'Neutral-Archive-Relief-Plan.json';need(h(p.read_bytes())==RELIEF,'wrong exact neutral polygon relief plan');plan=json.loads(p.read_bytes());d=relief/'neutral.npz';need(h(d.read_bytes())==plan['nativeReliefData'] and plan['signedRealmOverlapColumns']==0,'neutral plan data or mask differs');tmp=np.load(d);data={'neutral':{k:tmp[k] for k in ('foot','height','bottom','cap','sub','core','offset')}}
    chunks=collect_chunks(data);by=defaultdict(dict)
    for (cx,cz),jobs in chunks.items():
        n=region(cx,cz);i=cx%32+32*(cz%32);need(i not in CHANGED.get(n,()),'neutral touches exact nursery packet');by[n][i]=jobs
    with ZipFile(base) as old,ZipFile(out,'x') as dst:
        meta=json.loads(old.read('geometry-receipt.json'));rows=meta['regions'];oldNames=set(rows);proof={};total=cols=fast=partial=oldRaw=0
        for n in sorted(oldNames|by.keys()):
            if n not in by:raw=old.read(n);need(h(raw)==rows[n]['sha256'],'unrelated old region digest mismatch');zip_item(dst,n,raw);continue
            raw=old.read(n) if n in oldNames else bytes(8192);op=records(raw);pack=dict(op);rx,rz=map(int,n[9:-4].split('.'));delta=witness=newcols=quick=full=0
            for i,jobs in sorted(by[n].items()):
                cx,cz=rx*32+i%32,rz*32+i//32;T,B,C,S,R=tile(jobs,data);f=T!=EMPTY;num=int(f.sum());count=int((T[f].astype(np.int64)-B[f]+1).sum());newcols+=num;delta+=count
                if i not in op:
                    nbt=empty_chunk_nbt(cx,cz,T,B,C,S,R);pack[i]=encode(nbt);quick+=1
                    if quick==1:need(nbt==chunk_nbt(cx,cz,scalar_cells(T,B,C,S,R),**{k:v for k,v in nursery_opts(cx,cz).items() if k!='extra_dry'}),'neutral bulk codec reference differs')
                else:
                    opts=nursery_opts(cx,cz);before=parse_chunk(payload(op[i]),cx,cz,**opts);new=scalar_cells(T,B,C,S,R);need(not({p[::2] for p in before}&{p[::2] for p in new}),'neutral overwrites old occupied column');nbt=chunk_nbt(cx,cz,before|new,**{k:v for k,v in opts.items() if k!='extra_dry'});pack[i]=encode(nbt);a,b=raw_states(op[i]),raw_states(pack[i]);need(all(b.get(q)==v for q,v in a.items()) and len(b)-len(a)==count,'old exact native states changed or new count mismatch');witness+=len(a);full+=1
            native=rebuild(raw,pack);need(records(native)==pack and native[4096:8192]==raw[4096:8192],'neutral region/header mismatch');need(all(pack[i]==p for i,p in op.items() if i not in by[n]),'unrelated old packet changed');need(len(pack)-len(op)==quick,'neutral new packet census mismatch')
            row=rows.setdefault(n,{'chunks':0,'dry_blocks':0});row.update(sha256=h(native),chunks=row['chunks']+quick,dry_blocks=row['dry_blocks']+delta);zip_item(dst,n,native);total+=delta;cols+=newcols;fast+=quick;partial+=full;oldRaw+=witness;proof[n]={'changedPackets':sorted(by[n]),'newPackets':quick,'newColumns':newcols,'newDryBlocks':delta,'oldRawStatesExact':witness,'sourceRegionSha256':h(raw),'candidateRegionSha256':h(native)}
            print(n,'neutral actual columns',cols,'dry',total,flush=True,file=sys.stderr)
        need(cols==COLS and total==VOLUME,'neutral actual planned native census differs');meta['terrain_chunks']+=fast;meta['dry_blocks']+=total;rec={'schema':'origins/neutral-archive-native-landmass/1','base':BASE,'neutralReliefPlan':RELIEF,'explicitNeutralPolygon':plan['explicitNeutralPolygon'],'signedRealmOverlapColumns':0,'gates':plan['gates'],'regions':proof,'newTerrainColumns':cols,'newDryBlocks':total,'newNativeChunks':fast,'partialOldPackets':partial,'oldRawStatesExact':oldRaw,'newNativeRegions':sorted(set(rows)-oldNames),'nurseryChangedPackets':0,'oldOccupiedColumnsRewritten':0,'newRuntimeSites':0,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False};meta['composition']['neutralArchiveNativeLandmass']=rec
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF neutral Archive landmass polygon outside signed realm masks; no runtime or authority transfer.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],'waterSources':meta['source_water'],**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','relief','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
