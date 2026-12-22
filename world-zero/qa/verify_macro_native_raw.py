"""Independent packed native NBT readback of every macro-added voxel.
Derive actual new top raster only after byte-exact raw state/plan proof.
No reference writer or rendered image accepted as geometry evidence.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from save_evidence import NBT
from macro_native_landmass_build import BASE,RELIEF,EXPECTED_COLUMNS,EXPECTED_VOLUME,NAMES,EMPTY,collect_chunks,tile
from macro_native_surface_plan import X0,Z0,SZ,MASK
from macro_native_relief_plan import PALETTE,PROTECTED
from sparse_world import parse_masks
from mid_corridor_landform_infill import h,need,records,payload,raw_states,region
from compose_early_nursery_world_review import CHANGED
FULL='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39'
MAT_IDS={'minecraft:'+s:i for i,s in enumerate(PALETTE)}
def decode_values(p):
    entries=p['palette'];names=[]
    for entry in entries:
        need(set(entry)=={'Name'} and entry['Name'] in MAT_IDS,'unexpected native macro full-cube state');names.append(MAT_IDS[entry['Name']])
    need(len(set(names))==len(names)>0,'invalid macro native palette')
    if len(names)==1:
        need('data' not in p,'implicit one-element palette must have no data');return np.full(4096,names[0],np.uint8)
    bits=max(4,(len(names)-1).bit_length());per=64//bits;packed=np.frombuffer(p['data'],dtype='>u8').astype(np.uint64);need(len(packed)==(4096+per-1)//per,'invalid packed native section words')
    val=((packed[:,None]>>(np.arange(per,dtype=np.uint64)*bits))&((1<<bits)-1)).ravel()[:4096];need(np.max(val)<len(names),'native palette index overflow')
    return np.asarray(names,np.uint8)[val]
def decode_exact_new(p,cx,cz,T,B,C,S,R):
    raw=NBT(payload(p)).root();need((raw['DataVersion'],raw['xPos'],raw['zPos'],raw['yPos'],raw['Status'])==(3955,cx,cz,-4,'minecraft:full'),'wrong actual native chunk identity');need(not raw['block_entities'] and not raw['block_ticks'] and not raw['fluid_ticks'],'unexpected live/native entity/tick')
    f=T!=EMPTY;expectedSections=set();count=0;actualTop=np.full((16,16),EMPTY,np.int16);actualCap=np.zeros((16,16),np.uint8)
    for sec in raw['sections']:
        sy=sec['Y'];need(sy not in expectedSections and sec['biomes']=={'palette':['minecraft:plains']},'actual section/biome identity');expectedSections.add(sy)
        values=decode_values(sec['block_states']).reshape(16,16,16);Y=np.arange(sy*16,sy*16+16,dtype=np.int16)[:,None,None];depth=T-Y;expect=np.where(f&(Y>=B)&(Y<=T),np.where(depth==0,C,np.where(depth<=3,S,R)),0).astype(np.uint8)
        need(np.array_equal(values,expect),'one actual native new voxel differs from planned dry relief');solid=values!=0;need(np.any(solid),'encoded empty native section');count+=int(solid.sum())
        for i in range(16):
            mask=solid[i]&(sy*16+i>actualTop);actualTop[mask]=sy*16+i;actualCap[mask]=values[i][mask]
    sy0=int(B[f].min())//16;sy1=int(T[f].max())//16;need(expectedSections=={i for i in range(sy0,sy1+1) if np.any(f&(B<=i*16+15)&(T>=i*16))},'missing/extra native section in macro chunk');need(np.array_equal(actualTop,T) and np.array_equal(actualCap,C),'actual new top raster mismatch')
    return count,actualTop,actualCap

def verify(base,candidate,relief,mask,guards,out):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,relief/'Macro-Relief-Plan.json',mask,guards))==(BASE,FULL,RELIEF,MASK,PROTECTED),'wrong exact macro raw proof input');plan=json.loads((relief/'Macro-Relief-Plan.json').read_bytes());g=json.loads(guards.read_bytes());masks=parse_masks(json.loads(decompress(mask.read_bytes())));guard=set(map(tuple,g['columns']));data={}
    for r in NAMES:
        p=relief/(r+'.npz');need(h(p.read_bytes())==plan['realms'][r]['nativeReliefData'],'relief data hash mismatch');q=np.load(p);data[r]={k:q[k] for k in ('foot','height','bottom','cap','sub','core','offset')}
    chunks=collect_chunks(data);expected=Counter();actualHeight=np.full((SZ,SZ),EMPTY,np.int16);actualCap=np.zeros((SZ,SZ),np.uint8);actualOwner=np.zeros((SZ,SZ),np.uint8);dry=newPackets=oldPackets=oldStates=columns=0;regionCount=0;perRealm={r:Counter() for r in NAMES}
    with ZipFile(base) as a,ZipFile(candidate) as b:
        x,y=(json.loads(z.read('geometry-receipt.json')) for z in (a,b));r=y['composition']['macroNativeLandmass'];carry=dict(y['composition']);carry.pop('macroNativeLandmass');need(carry==x['composition'],'old source composition changed');need(x['regions'].keys()<=y['regions'].keys() and len(y['regions'])==84,'native region roster differs');actualRegions={n for n in y['regions'] if n not in x['regions'] or a.read(n)!=b.read(n)};need(actualRegions==set(r['regions']),'actual changed region list differs');need(y['terrain_chunks']==51176 and y['dry_blocks']==150169167 and y['source_water']==228,'native macro census differs')
        for n in sorted(actualRegions):
            ap=records(a.read(n)) if n in x['regions'] else {};bp=records(b.read(n));need(ap.keys()<=bp.keys(),'old native packet missing');rx,rz=map(int,n[9:-4].split('.'));diff={i for i in bp if bp[i]!=ap.get(i)};need(diff==set(r['regions'][n]['changedPackets']) and not(diff&set(CHANGED.get(n,()))),'actual macro changed unexpected or exact nursery packet')
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;need((cx,cz) in chunks,'actual changed macro packet has no exact authored tile');jobs=chunks.pop((cx,cz));T,B,C,S,R=tile(jobs,data);f=T!=EMPTY;owner=np.zeros((16,16),np.uint8)
                for realm,sz,sx,tz,tx in jobs:
                    sub=data[realm]['foot'][sz,sx];k=NAMES.index(realm)+1;owner[tz,tx][sub]=k
                    for zz,xx in np.argwhere(sub):
                        localx=tx.start+int(xx);localz=tz.start+int(zz);X,Z=cx*16+localx,cz*16+localz
                        need(masks[realm].get((cx,cz),(0,)*16)[localz]&(1<<localx) and (X,Z) not in guard,'actual macro column outside signed reserve or protected air')
                if i not in ap:
                    count,actualT,actualC=decode_exact_new(bp[i],cx,cz,T,B,C,S,R);newPackets+=1
                else:
                    aa,bb=raw_states(ap[i]),raw_states(bp[i]);need(all(bb.get(q)==v for q,v in aa.items()),'old actual native state changed');oldStates+=len(aa);oc={p[::2] for p in aa};added=bb.keys()-aa.keys();need(not(oc&{p[::2] for p in added}),'new macro added to old occupied column');count=len(added);actualT=np.full((16,16),EMPTY,np.int16);actualC=np.zeros((16,16),np.uint8)
                    for X,Y,Z in added:
                        need(f[Z,X] and B[Z,X]<=Y<=T[Z,X],'partial native added voxel outside exact plan');expected=C[Z,X] if Y==T[Z,X] else S[Z,X] if Y>=T[Z,X]-3 else R[Z,X];need(bb[X,Y,Z]=={'Name':'minecraft:'+PALETTE[int(expected)]},'partial native new material state differs')
                        if Y>actualT[Z,X]:actualT[Z,X]=Y;actualC[Z,X]=expected
                    need(np.array_equal(actualT,T) and np.array_equal(actualC,C),'actual partial native top raster differs');oldPackets+=1
                need(count==int((T[f].astype(np.int64)-B[f]+1).sum()),'macro actual contiguous core volume mismatch');dry+=count;columns+=int(f.sum())
                gx,gz=cx*16-X0,cz*16-Z0;need(np.all(actualHeight[gz:gz+16,gx:gx+16][f]==EMPTY),'duplicate actual native raster occupancy');actualHeight[gz:gz+16,gx:gx+16][f]=actualT[f];actualCap[gz:gz+16,gx:gx+16][f]=actualC[f];actualOwner[gz:gz+16,gx:gx+16][f]=owner[f]
                for k,realm in enumerate(NAMES,1):
                    selected=actualC[owner==k]
                    if selected.size:perRealm[realm].update({PALETTE[j]:int(n) for j,n in enumerate(np.bincount(selected,minlength=len(PALETTE))) if n})
            regionCount+=1;print(n,'actual columns',columns,'dry',dry,flush=True,file=sys.stderr)
    need(not chunks and columns==EXPECTED_COLUMNS and dry==EXPECTED_VOLUME and newPackets==32361 and oldPackets==4343 and oldStates==6551802,'full raw actual native macro census mismatch');np.savez_compressed(out,height=actualHeight,cap=actualCap,owner=actualOwner,offset=np.array([X0,Z0],np.int32),palette=np.array(PALETTE,dtype='U32'))
    return {'base':BASE,'archive':FULL,'actualNativeNewColumns':columns,'actualNativeNewDryBlocks':dry,'actualNewPackets':newPackets,'actualPartialPackets':oldPackets,'originalRawStatesExact':oldStates,'changedRegions':regionCount,'protectedColumnsExcluded':len(guard),'nurseryPacketChanges':0,'actualTopMaterialCoverage':{k:dict(v) for k,v in perRealm.items()},'actualNativeAddedTopRaster':h(out.read_bytes()),'rasterOrigin':[X0,Z0],'rasterSize':[SZ,SZ],'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','relief','mask','guards','out'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
