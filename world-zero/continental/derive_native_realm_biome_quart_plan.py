"""Offline actual e549 native quart-biome classification, no terrain or biome rewrite."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json,sys
import numpy as np
from scipy.ndimage import uniform_filter,maximum_filter
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform')]
from macro_native_landmass_build import h,need,records,payload
from offline_anvil import NBT
from verify_thunderhead_dreepy_hover_envelope import BASE
from main_route_rock_relief import guard_data
SURFACE='d041de9f93d0a95de81b6557bc89574a857a9ffbc605eecf8937e4c1dae86722'
X0,Z0,SIZE=-2688,-2912,5600
BIOME=('unoccupied','minecraft:plains','minecraft:snowy_taiga','minecraft:snowy_plains','minecraft:windswept_hills','minecraft:swamp','minecraft:badlands','minecraft:wooded_badlands','minecraft:eroded_badlands')
MATERIAL={'minecraft:air':0,'minecraft:snow_block':1,'minecraft:packed_ice':1,'minecraft:blue_ice':1,'minecraft:spruce_leaves':2,'minecraft:spruce_log':2,'minecraft:clay':3,'minecraft:moss_block':3,'minecraft:fern':3,'minecraft:acacia_leaves':4,'minecraft:acacia_log':4,'minecraft:blackstone':5,'minecraft:basalt':5,'minecraft:smooth_basalt':5,'minecraft:water':6}
def unpack(data,count,bits,indices=None):
    per=64//bits;words=np.frombuffer(data,dtype='>u8').astype(np.uint64)
    need(len(words)==(count+per-1)//per,'wrong exact native padded array shape')
    q=np.arange(count,dtype=np.uint64) if indices is None else np.asarray(indices,np.uint64)
    return ((words[q//per]>>((q%per)*bits))&((1<<bits)-1)).astype(np.int16)
def palette_values(sec,idx=None):
    p=sec['block_states'];pal=[v['Name']for v in p['palette']]
    if len(pal)==1:
        need('data' not in p,'unexpected singleton data');return pal,np.zeros(4096 if idx is None else len(idx),np.int16)
    bits=max(4,(len(pal)-1).bit_length());v=unpack(p['data'],4096,bits,idx);need(np.all(v<len(pal)),'native palette index overflow');return pal,v
def actual_surface(archive):
    high=np.full((SIZE,SIZE),-999,np.int16);category=np.zeros((SIZE,SIZE),np.uint8);water=np.zeros((SIZE,SIZE),bool)
    nc=ns=wc=0
    with ZipFile(archive)as a:
        m=json.loads(a.read('geometry-receipt.json'))
        for n,rd in sorted(m['regions'].items()):
            raw=a.read(n);need(h(raw)==rd['sha256'],'current region digest mismatch');rx,rz=map(int,n[9:-4].split('.'))
            for idx,packet in records(raw).items():
                cx,cz=rx*32+idx%32,rz*32+idx//32
                q=NBT(payload(packet)).root();need((q['xPos'],q['zPos'],q['DataVersion'])==(cx,cz,3955),'actual native chunk identity')
                heights=unpack(q['Heightmaps']['WORLD_SURFACE'],256,9).reshape(16,16);valid=heights>0
                y=heights-65;topcat=np.zeros((16,16),np.uint8);seen=np.zeros((16,16),bool);wet=np.zeros((16,16),bool)
                for sec in q['sections']:
                    sy=sec['Y'];need(sec['biomes']=={'palette':['minecraft:plains']},'unexpected prior native biome authority')
                    mask=valid&(y//16==sy)
                    if np.any(mask):
                        zz,xx=np.nonzero(mask);pal,v=palette_values(sec,xx+zz*16+(y[mask]%16)*256)
                        need(all(pal[int(i)]!='minecraft:air'for i in v),'WORLD_SURFACE reports actual air at top')
                        topcat[mask]=np.asarray([MATERIAL.get(pal[int(i)],7)for i in v],np.uint8);seen|=mask
                    if any(p['Name']=='minecraft:water' for p in sec['block_states']['palette']):
                        pal,v=palette_values(sec);wi=pal.index('minecraft:water');a0=v.reshape(16,16,16)==wi;wet|=np.any(a0,axis=0);wc+=int(a0.sum())
                    ns+=1
                need(np.array_equal(seen,valid),'not every native heightmap occupied top resolved')
                xx,zz=cx*16-X0,cz*16-Z0
                need(0<=xx<=SIZE-16 and 0<=zz<=SIZE-16,'native chunk outside exact signed surface grid')
                high[zz:zz+16,xx:xx+16][valid]=y[valid];category[zz:zz+16,xx:xx+16]=topcat;water[zz:zz+16,xx:xx+16]=wet;nc+=1
            if nc%5000<rd['chunks']:print('native chunks',nc,'sections',ns,flush=True,file=sys.stderr)
        need(nc==m['terrain_chunks']==52822 and wc==m['source_water']==2283,'actual current packet/source census differs')
    return high,category,water,nc,ns,wc
def derive(archive,surface,guard,topo,out):
    need((h(archive.read_bytes()),h(surface.read_bytes()))==(BASE,SURFACE),'wrong exact map or signed realm raster')
    owner=np.load(surface)['owner'];need(owner.shape==(SIZE,SIZE),'wrong exact signed owner grid')
    high,cap,water,nc,ns,wc=actual_surface(archive)
    occupied=high!=-999;N=SIZE//4
    def q(a):return a.reshape(N,4,N,4).transpose(0,2,1,3).reshape(N,N,16)
    native=q(occupied);count=native.sum(2);own=q(owner)
    pure=np.zeros((N,N),np.uint8)
    for k in (1,2,3):pure[np.all(own==k,axis=2)]=k
    # Any mixed realm/neutral boundary remains plains; no cross-realm expansion.
    plan=np.where(count>0,1,0).astype(np.uint8)
    avg=np.divide(q(np.where(occupied,high,0)).sum(2),count,where=count>0,out=np.zeros((N,N),float))
    def fraction(k):
        raw=q((cap==k)&occupied).sum(2)
        # 7 quart / 28-block local terrain context, not individual voxel noise.
        n=uniform_filter(raw.astype(np.float32),size=7,mode='constant')
        d=uniform_filter(count.astype(np.float32),size=7,mode='constant')
        return np.divide(n,d,where=d>0,out=np.zeros_like(n))
    snow,spruce,marsh,acacia,basalt=map(fraction,(1,2,3,4,5))
    art=(pure==1)&(count>0);zap=(pure==2)&(count>0);mol=(pure==3)&(count>0)
    # Actual tree/ground signatures and broad elevation define an OFF review
    # proposal, NOT an inference of current native biome or approved spawning.
    plan[art]=3
    plan[art&(spruce>.06)]=2
    plan[art&(avg>=125)&(snow<.36)&(spruce<.04)]=4
    wet=q(water).any(2)
    wet_near=maximum_filter(wet,size=7,mode='constant')
    plan[zap&(avg>=115)&(marsh<.42)]=4
    plan[zap&((wet_near)|(marsh>.58)&(avg<=100))]=5
    plan[mol]=6
    plan[mol&(basalt>.58)&(avg>=130)]=8
    plan[mol&(acacia>.045)]=7
    # Protected source-water & resource geometry flagged independently:
    # a planned cold biome around actual water remains HOLD even if its
    # individual native quart palette would encode. No production climate guard.
    protected=np.zeros((SIZE,SIZE),bool)
    pts=guard_data(guard,topo)
    for x,z in pts:
        if X0<=x<X0+SIZE and Z0<=z<Z0+SIZE:protected[z-Z0,x-X0]=True
    protected_quart=q(protected).any(2)
    cold_risk=art&maximum_filter(wet,size=9,mode='constant')
    need(not np.any((plan!=1)&(plan!=0)&(pure==0)) and np.all(plan[count==0]==0),'biome plan crossed signed realm or wrote unoccupied quart')
    # Output is classification raster only. No Anvil write, no runtime,
    # no chosen biome for protected positions independent of future guard.
    np.savez_compressed(out,biome=plan,pureRealm=pure,occupiedColumns=count.astype(np.uint8),actualWater=wet,protectedGeometry=protected_quart,coldWaterRisk=cold_risk,offset=np.array([X0,Z0],np.int32),quartWidth=np.int32(4),palette=np.array(BIOME,dtype='U32'))
    census={BIOME[k]:int(np.count_nonzero(plan==k))for k in range(len(BIOME))}
    by={name:{BIOME[k]:int(np.count_nonzero((plan==k)&(pure==n)))for k in range(1,len(BIOME))}for n,name in enumerate(('Articuno','Zapdos','Moltres'),1)}
    return {'schema':'origins/actual-native-realm-quart-biome-review-plan/1','archive':BASE,'signedOwnerRaster':SURFACE,'actualNativeChunks':nc,'actualNativeSections':ns,'actualSourceWaterCells':wc,
            'actualNativeOccupiedColumns':int(occupied.sum()),'actualNativeOccupiedQuarts':int(np.count_nonzero(count)),'actualQuartMixedOrNeutralBoundaryPlains':int(np.count_nonzero((count>0)&(pure==0))),'actualProtectedQuarts':int(protected_quart.sum()),'actualColdWaterRiskHeldQuarts':int(cold_risk.sum()),'planBiomeQuartCensus':census,'planPureRealmQuartCensus':by,
            'quartRaster':h(out.read_bytes()),'quartWidth':4,'worldOffsetXZ':[X0,Z0],'classificationUsesActualNativeTopMaterialAndHeight':True,'coldWaterRiskMarksSeparateHold':True,'nativeEncoded':False,'runtimeActivated':False,'weatherApproved':False,'spawnApproved':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('archive','surface','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(derive(**vars(p.parse_args())),sort_keys=True,indent=2))
