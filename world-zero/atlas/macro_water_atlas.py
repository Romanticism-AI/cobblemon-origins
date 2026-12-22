"""Render five actual scoped water habitats and Scoria Burrow on exact native map.
Water species are static alternatives, not active hunt beds or licensed spawn evidence.
"""
from argparse import ArgumentParser
from pathlib import Path
from base64 import b64decode
from io import BytesIO
import json
import numpy as np
from PIL import Image
import macro_landmass_atlas as m
from macro_ecotone_atlas import GEOM as OLD
BASE='c05dfc8b64fc4ea7eb560ed4af6262833e566c715b57a546cae667e1667fd3e2'
GEOM='146bde2498a3437c426bf59ad0c3c8bb5b3093f51b2d959a4813e88e089e2306'
RASTER='10027a807c0e60f23b4d602d8f8d22339f4804fcd1eefe46bc6f770958669ad3'
RAW='59ed63cffa8727e8ee22cac487b43d199cf83f8ce18e970bb239bc827dadd026'
STATIC='Dec22-Macro-Five-Water-Species-Static-OFF.json'
PLACES={
 'Rimeglass Riffle':('articuno',[-2321,164,-1460]),
 'Hollowice Tarn':('articuno',[-1551,105,-2611]),
 'Willowreed Oxbow':('zapdos',[880,72,438]),
 'Scoria Cistern Runoff':('moltres',[-971,84,806]),
 'Redwash Mineral Spring':('moltres',[-1306,114,496]),
}
def build(base,geometry,raster,proof,species,client,out):
    for p,pin in ((base,BASE),(geometry,GEOM),(raster,RASTER),(proof,RAW)):m.atlas.verify(p,pin)
    r=json.loads(proof.read_bytes());s=json.loads(species.read_bytes())
    m.need(r['archive']==s['geometry']==GEOM and r['actualTopRaster']==RASTER and r['actualChangedColumns']==1584 and r['actualSurfaceSourceWaterColumns']==1016 and r['nativeClient'] is False,'wrong exact native top archive')
    m.need(s['qualifiedStaticAlternatives']==9 and s['rotationSeatCapacity']==5 and s['simultaneousNewEntitiesAuthorized']==0 and s['nativeActivation'] is False,'not exact static species candidate')
    data=m.read_doc(base);m.need(data['sources']['new']==OLD and sum(data['counts']['new'].values())==13154941,'wrong exact base atlas')
    with np.load(raster,allow_pickle=False) as z:ys,cap,owner,offset,palette=(z[k] for k in ('height','cap','owner','offset','palette'))
    occ=ys!=m.EMPTY;m.need(ys.shape==cap.shape==owner.shape==(5600,5600) and tuple(offset)==(-2688,-2912) and occ.sum()==8504171,'exact current raster occupancy')
    water=np.nonzero((cap==list(palette).index('water'))&occ)
    actual={(int(x+offset[0]),int(ys[z,x]),int(z+offset[1])) for z,x in zip(*water)}
    m.need(actual=={tuple(v['xyz']) for v in r['waterSurfaceStates'] if v['state']=={'Name':'minecraft:water','Properties':{'level':'0'}}} and len(actual)==1016,'surface state proof mismatch')
    saved_top,saved_tint=m.textures.TOP_NAMES,m.textures.TINT
    try:
        m.textures.TOP_NAMES={**saved_top,'water':'water_still','podzol':'podzol_top','grass_block':'grass_block_top'}
        m.textures.TINT={**saved_tint,'water':(.25,.58,.90),'grass_block':(.55,.73,.38)}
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
    for name,(realm,feet) in PLACES.items():
        entries=[v for v in s['rows'] if v['pool']==name]
        names=', '.join(v['species']+' Lv '+v['canonical']['level'] for v in entries)
        data['access'].append({'realm':realm,'name':name,'category':'landmark','feet':entries[0]['bodyEnvelope']['observerFeet'],'detail':'Actual source-water habitat · potential static rotation: '+names+' · native insertion and behaviour OFF.'})
    data['access'].append({'realm':'moltres','name':'Scoria Burrow','category':'landmark','feet':[-1705,97,1905],'detail':'Physical dry cave · exploration candidate, no Pokémon population active.'})
    data['sources']['new']=GEOM;data['geometrySourceWater']=1987;data['waterStaticAlternatives']=9;data['waterSeats']=5
    original=base.read_text();start='const DATA=';end=';\nconst Q='
    prefix,tail=original.split(start,1);_,suffix=tail.split(end,1)
    with out.open('x',encoding='utf-8') as f:f.write(prefix+start+json.dumps(data,separators=(',',':')).replace('</','<\\/')+end+suffix)
    return {'geometry':GEOM,'base':OLD,'nativeTopColumns':sum(data['counts']['new'].values()),'waterColumns':1016,'sourceWaterCells':1987,'staticAlternatives':9,'rotationSeats':5,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','geometry','raster','proof','species','client','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
