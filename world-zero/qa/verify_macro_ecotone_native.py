"""Independent actual raw NBT topology-preserving proof for material-only macro successor."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,payload,h,need
from macro_native_relief_plan import PALETTE
from verify_macro_native_raw import decode_values
from save_evidence import NBT
from macro_ecotone_native_build import BASE,MACRO,OLD
def verify(base,candidate,old,raster,out):
    need(h(base.read_bytes())==BASE and h(old.read_bytes())==OLD,'wrong exact parent/premacro')
    actual={k:v for k,v in np.load(raster).items()};height=actual['height'];cap=actual['cap'];x0,z0=actual['offset'];pairs=Counter();changed=0;exact=0;packetCount=0
    with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as c:
        A,B=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];r=B['composition']['macroEcotoneMaterials'];other=dict(B['composition']);other.pop('macroEcotoneMaterials');need(other==A['composition'],'earlier composition altered');need(A['terrain_chunks']==B['terrain_chunks'] and A['dry_blocks']==B['dry_blocks'] and A['source_water']==B['source_water'],'native totals changed');need(A['regions'].keys()==B['regions'].keys(),'region roster changed')
        changedRegions={n for n in A['regions'] if a.read(n)!=b.read(n)};need(changedRegions==set(r['changedRegions']),'actual changed regions mismatch')
        for n in sorted(changedRegions):
            p,q=records(a.read(n)),records(b.read(n));o=records(c.read(n)) if n in c.namelist() else {};diff={i for i in p if p[i]!=q[i]};need(p.keys()==q.keys() and diff==set(r['changedRegions'][n]['packets']) and not diff&o.keys(),'actual changed prior or unlisted packet');rx,rz=map(int,n[9:-4].split('.'));local=0
            for i in sorted(diff):
                u,v=[NBT(payload(z)).root() for z in (p[i],q[i])];us={s['Y']:s for s in u.pop('sections')};vs={s['Y']:s for s in v.pop('sections')};need(u==v and us.keys()==vs.keys(),'actual native metadata changed');cx,cz=rx*32+i%32,rz*32+i//32;tx,tz=cx*16-x0,cz*16-z0;T=height[tz:tz+16,tx:tx+16];C=cap[tz:tz+16,tx:tx+16]
                for sy in us:
                    U,V=us[sy],vs[sy];aa=decode_values(U.pop('block_states')).reshape(16,16,16);bb=decode_values(V.pop('block_states')).reshape(16,16,16);need(U==V and np.array_equal(aa!=0,bb!=0),'actual native collision/solid occupancy changed');d=aa!=bb;Y=np.arange(sy*16,sy*16+16,dtype=np.int16)[:,None,None];need(np.all(~d|(Y==T)),'actual non-surface voxel changed')
                    for yy,zz,xx in np.argwhere(d):
                        need(C[zz,xx]==aa[yy,zz,xx],'actual source cap mismatch');C[zz,xx]=bb[yy,zz,xx]
                    unique,counts=np.unique(aa[d].astype(np.int16)*len(PALETTE)+bb[d],return_counts=True)
                    for key,num in zip(unique,counts):pairs[(PALETTE[int(key)//len(PALETTE)],PALETTE[int(key)%len(PALETTE)])]+=int(num)
                    local+=int(d.sum());exact+=int((aa==bb).sum())
                packetCount+=1
            need(local==r['changedRegions'][n]['surfaceReplacements'],'native cap replacement count mismatch');changed+=local;print(n,changed,flush=True,file=sys.stderr)
    need(changed==r['surfaceReplacements'] and {k+' -> '+j:v for (k,j),v in sorted(pairs.items())}==r['pairs'],'actual native materials differ from receipt');np.savez_compressed(out,**actual)
    return {'base':BASE,'archive':h(candidate.read_bytes()),'actualChangedTopCaps':changed,'actualUnchangedSectionVoxels':exact,'actualChangedPackets':packetCount,'actualChangedRegions':len(changedRegions),'actualOccupancyChanges':0,'actualNativeHeightmapChanges':0,'actualPreviousMixedPacketChanges':0,'actualNativeTopRaster':h(out.read_bytes()),'allPriorRouteDistancesPreservedByExactOccupancyEquivalence':True,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','old','raster','out'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
