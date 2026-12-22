"""Review exact native cap-only macro ecotones atop certified neutral/Pith atlas."""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
from base64 import b64decode
import json
import numpy as np
from PIL import Image
import macro_landmass_atlas as m
from neutral_archive_atlas import PITH
BASE='020b62eef0574378e9640face4c8b3ede841d43e162589a294481073292a49b4'
GEOM='ffd3e9faaafc5cabbcdbbc778c01ef3d0257aad78e0055f2718bb33364b1d259'
RASTER='16e52906cb1ff6fb9d3d0e52f854d9a5fd65de59ac6eb06afec9e83ff7b0d82e'
RAW='c4da931d3a8bc1cda830d54336ab5d1b6b40d72baa9d8c4a94bcf5fe3cbb7446'
CODEC='b96275fd45c7ad8b3b2644ed5b8033bfa5f7131be9356864f886e5fdffb2285c'
def build(base,geometry,raster,proof,codec,client,out):
    for p,pin in ((base,BASE),(geometry,GEOM),(raster,RASTER),(proof,RAW),(codec,CODEC)):m.atlas.verify(p,pin)
    r=json.loads(proof.read_bytes());m.need(r['archive']==GEOM and r['base']==PITH and r['actualNativeTopRaster']==RASTER and r['actualChangedTopCaps']==1599696 and r['actualOccupancyChanges']==r['actualNativeHeightmapChanges']==r['actualPreviousMixedPacketChanges']==0 and r['allPriorRouteDistancesPreservedByExactOccupancyEquivalence'] is True,'exact cap-only proof')
    data=m.read_doc(base);m.need(data['sources']['new']==PITH and sum(data['counts']['new'].values())==13154941,'exact prior top census')
    with np.load(raster,allow_pickle=False) as z:ys,cap,owner,offset,palette=(z[k] for k in ('height','cap','owner','offset','palette'))
    occ=ys!=m.EMPTY;m.need(ys.shape==cap.shape==owner.shape==(5600,5600) and tuple(offset)==(-2688,-2912) and occ.sum()==8504171,'exact native macro raster')
    saved_top,saved_tint=m.textures.TOP_NAMES,m.textures.TINT
    try:
        m.textures.TOP_NAMES={**saved_top,'podzol':'podzol_top','grass_block':'grass_block_top','spruce_log[axis=x]':'spruce_log','spruce_log[axis=z]':'spruce_log','oak_log':'oak_log_top','birch_log':'birch_log_top'}
        m.textures.TINT={**saved_tint,'grass_block':(.55,.73,.38),'oak_leaves':(.54,.69,.37),'birch_leaves':(.54,.70,.40)}
        stock=m.atlas.palette(client,{'minecraft:'+str(p) for p in palette if p!='air'})
    finally:m.textures.TOP_NAMES=saved_top;m.textures.TINT=saved_tint
    colors=np.zeros((len(palette),3),np.float32)
    for i,n in enumerate(palette):
        if n!='air':colors[i]=stock['minecraft:'+str(n)]
    def section(x0,z0,size,src,fill):
        a=np.full((size,size),fill,dtype=src.dtype);x=x0-int(offset[0]);z=z0-int(offset[1])
        l=max(0,x);rr=min(src.shape[1],x+size);t=max(0,z);b=min(src.shape[0],z+size)
        if rr>l and b>t:a[t-z:b-z,l-x:rr-x]=src[t:b,l:rr]
        return a
    count=0
    for t in data['tiles']:
        if t.get('old')=='new':t['old']=t['new']
        x,z=t['tile'];patch=section(x-1,z-1,514,ys,m.EMPTY);v=patch[1:-1,1:-1].astype(np.float32);occupied=v!=m.EMPTY
        if not occupied.any():continue
        old=np.array(Image.open(BytesIO(b64decode(t['new']))).convert('RGBA'))
        m.need(np.all(old[:,:,3][occupied]==255),'ecotone replaces previously absent terrain')
        neigh=lambda a:np.where(a==m.EMPTY,v,a)
        gx=(neigh(patch[1:-1,2:])-neigh(patch[1:-1,:-2]))*.5;gz=(neigh(patch[2:,1:-1])-neigh(patch[:-2,1:-1]))*.5
        shade=np.clip(.93+(-gx-gz)*.055,.57,1.25)
        rgb=np.clip(np.rint(colors[section(x,z,512,cap,0)]*shade[:,:,None]),0,255).astype(np.uint8)
        old[occupied,:3]=rgb[occupied];t['new']=m.png(old);count+=int(occupied.sum())
    m.need(count==8504171,'native top replacement incomplete')
    data['sources']['new']=GEOM;data['macroEcotoneTopCaps']=r['actualChangedTopCaps']
    original=base.read_text();start='const DATA=';end=';\nconst Q='
    m.need(original.count(start)==1 and end in original,'exact previous HTML')
    prefix,tail=original.split(start,1);old_data,suffix=tail.split(end,1)
    with out.open('x',encoding='utf-8') as f:f.write(prefix+start+json.dumps(data,separators=(',',':')).replace('</','<\\/')+end+suffix)
    return {'geometry':GEOM,'base':PITH,'nativeTopColumns':sum(data['counts']['new'].values()),'macroRecoloredActualCaps':1599696,'occupancyChanges':0,'nativeRawProof':RAW,'nativeCodecProof':CODEC,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','geometry','raster','proof','codec','client','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
