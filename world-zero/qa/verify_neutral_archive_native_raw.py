"""Independent every-neutral-voxel native raw and no signed realm overlap proof."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from neutral_archive_native_build import BASE,RELIEF,COLS,VOLUME
from macro_native_surface_plan import X0,Z0,SZ
from macro_native_relief_plan import SURFACE,PROTECTED,PALETTE
from macro_native_landmass_build import collect_chunks,tile
from verify_macro_native_raw import decode_exact_new
from mid_corridor_landform_infill import h,need,records,raw_states
from compose_early_nursery_world_review import CHANGED
FULL='7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f'
def verify(base,candidate,relief,surface,guards,raster):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,relief/'Neutral-Archive-Relief-Plan.json',surface,guards))==(BASE,FULL,RELIEF,SURFACE,PROTECTED),'wrong neutral exact inputs');p=json.loads((relief/'Neutral-Archive-Relief-Plan.json').read_bytes());d=relief/'neutral.npz';need(h(d.read_bytes())==p['nativeReliefData'],'exact neutral terrain plan mismatch');n=np.load(d);data={'neutral':{k:n[k] for k in ('foot','height','bottom','cap','sub','core','offset')}};s=np.load(surface);owner=s['owner'];guard=set(map(tuple,json.loads(guards.read_bytes())['columns']));chunks=collect_chunks(data);columns=dry=newPackets=oldPackets=oldStates=0;actualT=np.full(n['foot'].shape,-999,np.int16);actualC=np.zeros(n['foot'].shape,np.uint8);X1,Z1=map(int,n['offset']);mats=Counter()
    with ZipFile(base) as a,ZipFile(candidate) as b:
        x,y=(json.loads(z.read('geometry-receipt.json')) for z in (a,b));r=y['composition']['neutralArchiveNativeLandmass'];carry=dict(y['composition']);carry.pop('neutralArchiveNativeLandmass');need(carry==x['composition'] and x['regions'].keys()==y['regions'].keys(),'prior macro composition/region roster changed');actual={name for name in x['regions'] if a.read(name)!=b.read(name)};need(actual==set(r['regions']),'actual neutral changed region list differs')
        for name in sorted(actual):
            ap,bp=(records(z.read(name)) for z in (a,b));need(ap.keys()<=bp.keys(),'old native packet missing');rx,rz=map(int,name[9:-4].split('.'));diff={i for i in bp if bp[i]!=ap.get(i)};need(diff==set(r['regions'][name]['changedPackets']) and not(diff&set(CHANGED.get(name,()))),'neutral unexpected/old nursery packet change')
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;need((cx,cz) in chunks,'actual changed neutral packet not authored');jobs=chunks.pop((cx,cz));T,B,C,S,R=tile(jobs,data);f=T!=-999
                for zz,xx in np.argwhere(f):
                    X,Z=cx*16+int(xx),cz*16+int(zz);need(owner[Z-Z0,X-X0]==0 and (X,Z) not in guard,'actual neutral column overlaps signed realm or protected air')
                if i not in ap:count,t,c=decode_exact_new(bp[i],cx,cz,T,B,C,S,R);newPackets+=1
                else:
                    aa,bb=raw_states(ap[i]),raw_states(bp[i]);need(all(bb.get(q)==v for q,v in aa.items()),'prior macro native raw voxel changed');oldStates+=len(aa);add=bb.keys()-aa.keys();need(not({q[::2] for q in aa}&{q[::2] for q in add}),'neutral old occupied column edited');t=np.full((16,16),-999,np.int16);c=np.zeros((16,16),np.uint8);count=len(add)
                    for X,Y,Z in add:
                        need(f[Z,X] and B[Z,X]<=Y<=T[Z,X],'partial neutral additional native voxel not intended');m=C[Z,X] if Y==T[Z,X] else S[Z,X] if Y>=T[Z,X]-3 else R[Z,X];need(bb[X,Y,Z]=={'Name':'minecraft:'+PALETTE[int(m)]},'actual new neutral material differs')
                        if Y>t[Z,X]:t[Z,X]=Y;c[Z,X]=m
                    need(np.array_equal(t,T) and np.array_equal(c,C),'partial neutral actual native top differs');oldPackets+=1
                need(count==int((T[f].astype(np.int64)-B[f]+1).sum()),'neutral actual contiguous core volume');dry+=count;columns+=int(f.sum());mats.update({PALETTE[j]:int(v) for j,v in enumerate(np.bincount(c[f],minlength=len(PALETTE))) if v})
                for _,sz,sx,tz,tx in jobs:
                    present=f[tz,tx];need(np.all(actualT[sz,sx][present]==-999),'duplicate actual neutral top raster');actualT[sz,sx][present]=t[tz,tx][present];actualC[sz,sx][present]=c[tz,tx][present]
        need(not chunks and columns==COLS and dry==VOLUME and newPackets==1644 and oldPackets==180 and oldStates==180782 and y['terrain_chunks']==52820 and y['dry_blocks']==154958389 and y['source_water']==228,'neutral actual native census differs')
    np.savez_compressed(raster,height=actualT,cap=actualC,offset=np.array([X1,Z1],np.int32),palette=np.array(PALETTE,dtype='U32'));return {'archive':FULL,'base':BASE,'actualNewNeutralColumns':columns,'actualNewDryCells':dry,'actualNewPackets':newPackets,'partialOldPackets':oldPackets,'oldRawStatesExact':oldStates,'signedRealmOverlapColumns':0,'nurseryChangedPackets':0,'actualNeutralAddedTopRaster':h(raster.read_bytes()),'rasterOrigin':[X1,Z1],'rasterShape':list(actualT.shape),'actualNeutralMaterialCoverage':dict(mats),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','relief','surface','guards','raster'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
