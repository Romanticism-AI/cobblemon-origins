"""Actual macro canopy atlas; no synthetic tree icons painted over empty terrain."""
from argparse import ArgumentParser
from pathlib import Path
from base64 import b64decode
from io import BytesIO
from zipfile import ZipFile
import json,sys
import numpy as np
from PIL import Image
import macro_landmass_atlas as m
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('qa','continental','platform','wildlife/renewable_population','economy')]
from verify_signed_population_late_commercial_map import geom
from macro_water_species_candidates import air,dry
BASE='0c4eab535e6f9d2ea7977eb2fd48151bb9ed698721860cdaf0f548d26bd6d3eb'
GEOM='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
RASTER='e5f600f4bc52f5efca833e762f041060911fec1b9d533532a9f1ba1dff1c33fc'
NATIVE='6f2751adb0e003026a7024e77a81c0f1f1ce02d110bf9ab71f4ff07421e62d4c'
TOPO='fa6d2db43f56aadd17639a15f3d13636844a41d763093eaf8d60f51bbf5fb782'
def build(base,geometry,raster,native,topology,client,out):
    for p,pin in ((base,BASE),(geometry,GEOM),(raster,RASTER),(native,NATIVE),(topology,TOPO)):m.atlas.verify(p,pin)
    r=json.loads(native.read_bytes());q=json.loads(topology.read_bytes())
    m.need(r['archive']==q['archive']==GEOM and len(r['trees'])==1060 and r['nativeAddedBlocks']==168477 and len(r['groves'])==12,'wrong exact groves')
    data=m.read_doc(base);m.need(data['sources']['new']=='146bde2498a3437c426bf59ad0c3c8bb5b3093f51b2d959a4813e88e089e2306','wrong exact previous atlas')
    with np.load(raster,allow_pickle=False) as z:ys,cap,owner,offset,palette=(z[k] for k in ('height','cap','owner','offset','palette'))
    occ=ys!=m.EMPTY;m.need(ys.shape==cap.shape==owner.shape==(5600,5600) and tuple(offset)==(-2688,-2912) and occ.sum()==8504171,'exact current raster occupancy')
    saved_top,saved_tint=m.textures.TOP_NAMES,m.textures.TINT
    try:
        m.textures.TOP_NAMES={**saved_top,'water':'water_still','spruce_log':'spruce_log_top','oak_log':'oak_log_top','acacia_log':'acacia_log_top','grass_block':'grass_block_top'}
        m.textures.TINT={**saved_tint,'water':(.25,.58,.90),'spruce_leaves':(.46,.60,.43),'oak_leaves':(.54,.69,.37),'acacia_leaves':(.59,.66,.37)}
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
        m.need(np.all(old[:,:,3][occupied]==255),'macro top column missing')
        neigh=lambda a:np.where(a==m.EMPTY,v,a)
        gx=(neigh(patch[1:-1,2:])-neigh(patch[1:-1,:-2]))*.5;gz=(neigh(patch[2:,1:-1])-neigh(patch[:-2,1:-1]))*.5
        shade=np.clip(.93+(-gx-gz)*.055,.57,1.25)
        rgb=np.clip(np.rint(colors[section(x,z,512,cap,0)]*shade[:,:,None]),0,255).astype(np.uint8)
        old[occupied,:3]=rgb[occupied];t['new']=m.png(old);count+=int(occupied.sum())
    m.need(count==8504171,'macro top rendering incomplete')
    with ZipFile(geometry) as gz:
        cell,_,_=geom(gz)
        for name,g in sorted(r['groves'].items()):
            X,Z=g['centerXZ'];roots=sorted(g['roots'],key=lambda v:((v[0]-X)**2+(v[2]-Z)**2,v));stand=None
            for x,y,z in roots[:8]:
                for dx,dz in ((2,0),(-2,0),(0,2),(0,-2),(3,0),(-3,0),(0,3),(0,-3)):
                    for dy in (0,-1,1,-2,2):
                        p=(x+dx,y+dy,z+dz)
                        if dry(cell((p[0],p[1]-1,p[2]))) and all(air(cell((p[0],p[1]+j,p[2]))) for j in (0,1)):stand=p;break
                    if stand:break
                if stand:break
            m.need(stand,'no actual dry marker for '+name)
            data['access'].append({'realm':g['realm'],'name':name,'category':'landmark','feet':stand,'detail':f"{g['trees']} native custom trees · actual dry local viewing stance; exploration landmark, no extractable node or population active."})
    data['access'].append({'realm':'moltres','name':'Redwash Flint Grotto','category':'landmark','feet':[-1398,123,550],'detail':'Actual dry cave entrance and Dwebble Lv 5 static body envelope · wildlife not enabled.'})
    data['sources']['new']=GEOM;data['woodlandPhysicalTrees']=1060;data['woodlandGroves']=12
    original=base.read_text();start='const DATA=';end=';\nconst Q='
    prefix,tail=original.split(start,1);_,suffix=tail.split(end,1)
    with out.open('x',encoding='utf-8') as f:f.write(prefix+start+json.dumps(data,separators=(',',':')).replace('</','<\\/')+end+suffix)
    return {'geometry':GEOM,'nativeTopColumns':sum(data['counts']['new'].values()),'nativeTrees':1060,'woodlandGroves':12,'nativeAddedVoxels':168477,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','geometry','raster','native','topology','client','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
