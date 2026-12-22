"""Streaming native Anvil macro landmass encoding from exact relief and old world.
Entire new 16x16 chunks use byte-equivalent vectorized dry codec; old partial
packets are rebuilt by the original native writer with old raw states exact.
"""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_surface_plan import BASE,NAMES,EMPTY
from macro_native_relief_plan import PALETTE
from macro_bulk_native_codec import empty_chunk_nbt,scalar_cells
from mid_corridor_landform_infill import h,need,region,records,payload,parse_chunk,chunk_nbt,encode,rebuild,zip_item,raw_states
from compose_early_nursery_world_review import CHANGED
from verify_early_nursery_world_combined import nursery_opts
RELIEF='5f4eeef8467be8b2caea467dcacbb692847b0efc76b1475ae320443779aa67d5'
EXPECTED_COLUMNS=8504171;EXPECTED_VOLUME=93798839

def collect_chunks(data):
    chunks=defaultdict(list)
    for r,d in data.items():
        f=d['foot'];X,Z=map(int,d['offset']);H,W=f.shape
        for cz in range(Z//16,(Z+H-1)//16+1):
            z0=max(0,cz*16-Z);z1=min(H,cz*16+16-Z);tz0=Z+z0-cz*16
            for cx in range(X//16,(X+W-1)//16+1):
                x0=max(0,cx*16-X);x1=min(W,cx*16+16-X)
                if not np.any(f[z0:z1,x0:x1]):continue
                tx0=X+x0-cx*16;chunks[cx,cz].append((r,slice(z0,z1),slice(x0,x1),slice(tz0,tz0+z1-z0),slice(tx0,tx0+x1-x0)))
    return chunks

def tile(jobs,data):
    top=np.full((16,16),EMPTY,np.int16);bottom=np.full((16,16),EMPTY,np.int16);cap=np.zeros((16,16),np.uint8);sub=cap.copy();core=cap.copy()
    for r,z,x,tz,tx in jobs:
        D=data[r];f=D['foot'][z,x];need(not np.any((top[tz,tx]!=EMPTY)&f),'signed realms overlap native macro chunk')
        for k,out in (('height',top),('bottom',bottom),('cap',cap),('sub',sub),('core',core)):out[tz,tx][f]=D[k][z,x][f]
    return top,bottom,cap,sub,core

def build(base,relief,out):
    need(h(base.read_bytes())==BASE,'wrong exact native base');receipt=relief/'Macro-Relief-Plan.json';need(h(receipt.read_bytes())==RELIEF,'wrong exact relief manifest');plan=json.loads(receipt.read_bytes());need(plan['base']==BASE and not plan['nativeEncoded'],'relief base or status differs')
    data={}
    for r in NAMES:
        p=relief/(r+'.npz');need(h(p.read_bytes())==plan['realms'][r]['nativeReliefData'],'exact relief tile plan differs');d=np.load(p);data[r]={k:d[k] for k in ('foot','height','bottom','cap','sub','core','offset')}
    chunks=collect_chunks(data);by=defaultdict(dict)
    for (cx,cz),jobs in chunks.items():
        n=region(cx,cz);i=cx%32+32*(cz%32);need(i not in CHANGED.get(n,()),'exact nursery packet would be edited');by[n][i]=jobs
    with ZipFile(base) as old,ZipFile(out,'x') as dst:
        meta=json.loads(old.read('geometry-receipt.json'));rows=meta['regions'];oldNames=set(rows);allNames=sorted(oldNames|by.keys());proof={};total=0;cols=0;chunkCount=0;fast=0;partial=0;oldRaw=0
        for n in allNames:
            if n not in by:
                raw=old.read(n);need(h(raw)==rows[n]['sha256'],'old unchanged region digest mismatch');zip_item(dst,n,raw);continue
            raw=old.read(n) if n in oldNames else bytes(8192);oldpack=records(raw);pack=dict(oldpack);rx,rz=map(int,n[9:-4].split('.'));delta=witness=0;newcols=0;quick=full=0
            for i,jobs in sorted(by[n].items()):
                cx,cz=rx*32+i%32,rz*32+i//32;T,B,C,S,R=tile(jobs,data);f=T!=EMPTY;num=int(f.sum());count=int((T[f].astype(np.int64)-B[f]+1).sum());newcols+=num;delta+=count
                if i not in oldpack:
                    nbt=empty_chunk_nbt(cx,cz,T,B,C,S,R);pack[i]=encode(nbt);quick+=1
                    if quick==1:
                        # Independent exact reference bytes sampling of
                        # one bulk new packet in every physical region.
                        sample=scalar_cells(T,B,C,S,R);need(nbt==chunk_nbt(cx,cz,sample,**{k:v for k,v in nursery_opts(cx,cz).items() if k!='extra_dry'}),'bulk codec reference bytes differ')
                else:
                    opts=nursery_opts(cx,cz);before=parse_chunk(payload(oldpack[i]),cx,cz,**opts);new=scalar_cells(T,B,C,S,R);need(not({q[::2] for q in before}&{q[::2] for q in new}),'macro tries occupied old native column');chosen={k:v for k,v in opts.items() if k!='extra_dry'};nbt=chunk_nbt(cx,cz,before|new,**chosen);pack[i]=encode(nbt);a,b=raw_states(oldpack[i]),raw_states(pack[i]);need(all(b.get(q)==v for q,v in a.items()),'old native raw block properties changed');need(len(b)-len(a)==count,'actual partial native cell count differs');witness+=len(a);full+=1
            native=rebuild(raw,pack);need(records(native)==pack,'macro native region packet table mismatch');need(all(pack[i]==v for i,v in oldpack.items() if i not in by[n]),'unrelated old packet changed');need(native[4096:8192]==raw[4096:8192],'old region timestamp header changed')
            net=len(pack)-len(oldpack);need(net==quick,'macro chunk census differs');row=rows.setdefault(n,{'chunks':0,'dry_blocks':0});row.update(sha256=h(native),chunks=row['chunks']+net,dry_blocks=row['dry_blocks']+delta);zip_item(dst,n,native);total+=delta;cols+=newcols;chunkCount+=net;fast+=quick;partial+=full;oldRaw+=witness
            proof[n]={'changedPackets':sorted(by[n]),'newPackets':net,'newColumns':newcols,'newDryBlocks':delta,'oldRawStatesExact':witness,'bulkReferenceChecked':bool(quick),'sourceRegionSha256':h(raw),'candidateRegionSha256':h(native)}
            print(n,'columns',cols,'dry',total,'quick',fast,'old partial',partial,flush=True,file=sys.stderr)
        need(cols==EXPECTED_COLUMNS and total==EXPECTED_VOLUME,'macro exact planned native terrain census differs');meta['terrain_chunks']+=chunkCount;meta['dry_blocks']+=total
        record={'schema':'origins/macro-native-landmass/1','base':BASE,'nativeReliefPlan':RELIEF,'realms':plan['realms'],'regions':proof,'newTerrainColumns':cols,'newDryBlocks':total,'newNativeChunks':chunkCount,'bulkNewPackets':fast,'partialOldPackets':partial,'oldRawStatesExact':oldRaw,'newNativeRegions':sorted(set(rows)-oldNames),'nurseryChangedPackets':0,'oldOccupiedColumnsRewritten':0,'newRuntimeSites':0,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False};meta['composition']['macroNativeLandmass']=record
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native macro realm landmass review, no runtime, no stage authority repin.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],'waterSources':meta['source_water'],**record}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','relief','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
