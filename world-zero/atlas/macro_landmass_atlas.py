"""Incremental actual native macro map, not a planned reserve or synthetic terrain.
The 8.5M-column top raster comes from independent packed Anvil full-state audit;
previous unchanged native tiles are retained, four landmark tiles rebuilt.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from base64 import b64decode,b64encode
from io import BytesIO
from collections import Counter
import json,re
import numpy as np
from PIL import Image
import expanded_seventy_two_atlas as previous
from compose_early_nursery_world_review import CHANGED
from realm_footprint import bounded_read,owners
atlas=previous.atlas;textures=previous.textures
BASE_HTML='1a675c098ef492e225486f34b4da7950033961ed6f801121ca0c0cc3a1c4eeb7'
BASE='26c2773e3a4fa7be5825e8bdd3032dbea3249d426052eaef13268988c0d14d1a'
LANDMARK='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
MACRO='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39'
RASTER='fcdcf7eadd4c8532faad7638dce7528cd448ca34bb71ad5d7efe416f7b3905bb'
RAW='8b5df47e6a8a3f26c40616138321674e83d3bdc48f29f72680f29d53717242de'
EMPTY=-999
REALMS=('neutral','articuno','zapdos','moltres')
def h(x):return sha256(x).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def read_doc(html):
    text=html.read_text();start='const DATA=';end=';\nconst Q='
    need(text.count(start)==1 and end in text,'wrong standalone atlas structure')
    return json.loads(text.split(start,1)[1].split(end,1)[0])
def png(raw):
    f=BytesIO();Image.fromarray(raw,'RGBA').save(f,format='PNG',compress_level=6);return b64encode(f.getvalue()).decode('ascii')
def build(base_html,previous_archive,landmark,macro,raster_path,proof,client,mask,out,route_proof=None):
    for path,pin in ((base_html,BASE_HTML),(previous_archive,BASE),(landmark,LANDMARK),(macro,MACRO),(raster_path,RASTER),(proof,RAW),(mask,atlas.MASK)):atlas.verify(path,pin)
    raw=json.loads(proof.read_bytes());need(raw['archive']==MACRO and raw['base']==LANDMARK and raw['actualNativeNewColumns']==8504171 and raw['actualNativeAddedTopRaster']==RASTER,'wrong exact raw native top proof')
    data=read_doc(base_html);need(data['sources']['new']==BASE and len(data['tiles'])==56 and data['physicalHunts']==72,'wrong exact prior map')
    with np.load(raster_path,allow_pickle=False) as z:
        ys=z['height'];cap=z['cap'];owner=z['owner'];offset=z['offset'];palette=z['palette']
    need(ys.shape==cap.shape==owner.shape==(5600,5600) and ys.dtype==np.int16 and tuple(offset)==(-2688,-2912) and np.count_nonzero(ys!=EMPTY)==8504171 and np.all((owner>0)==(ys!=EMPTY)),'exact native raster dimensions/occupancy')
    need(np.all(cap[ys!=EMPTY]>0) and np.all(cap<len(palette)),'invalid exact native top palette')
    counts=Counter(data['counts']['new']);added={REALMS[k]:int(np.count_nonzero(owner==k)) for k in (1,2,3)};counts.update(added)
    own,_=owners(bounded_read(mask));tiles={tuple(t['tile']):dict(t) for t in data['tiles']}
    # Resolve old aliases against the exact old base before changing new tiles.
    for tile in tiles.values():
        if tile.get('old')=='new':tile['old']=tile['new']
    saved_top,saved_tint=textures.TOP_NAMES,textures.TINT;prior=previous.opts
    def opts(cx,cz):
        o=prior(cx,cz);n=f'region/r.{cx//32}.{cz//32}.mca';i=cx%32+32*(cz%32)
        if n in CHANGED and i in CHANGED[n]:o['commercial_shelf']=True;o['stormfern_hosts']=True
        return o
    try:
        previous.opts=opts
        textures.TOP_NAMES={**saved_top,'podzol':'podzol_top','smithing_table':'smithing_table_top','water':'water_still','grass_block':'grass_block_top','spruce_log[axis=x]':'spruce_log','spruce_log[axis=z]':'spruce_log','oak_log':'oak_log_top','birch_log':'birch_log_top'}
        textures.TINT={**saved_tint,'water':(.25,.58,.90),'grass_block':(.55,.73,.38),'oak_leaves':(.54,.69,.37),'birch_leaves':(.54,.70,.40)}
        with ZipFile(previous_archive) as a,ZipFile(landmark) as b,ZipFile(macro) as c:
            ma,mb,mc=(json.loads(z.read('geometry-receipt.json'))['regions'] for z in (a,b,c))
            changed=[n for n in mb if ma[n]['sha256']!=mb[n]['sha256']]
            need(len(changed)==4 and len(mc)==84 and len(set(mc)-set(mb))==28,'exact native macro and landmark region roster')
            for n in changed:
                rx,rz=map(int,atlas.REGION.fullmatch(n).groups());top=previous.surface(b.read(n),rx,rz);colors=atlas.palette(client,{m for _,m in top.values()})
                new,cc=atlas.raster(top,colors,rx,rz,own);key=(rx*512,rz*512)
                old_pixels=np.asarray(Image.open(BytesIO(b64decode(tiles[key]['new']))).convert('RGBA'))
                need(old_pixels[:,:,3].astype(bool).sum()==sum(cc.values()),'landmark top occupancy count changed')
                tiles[key]['new']=new
            stock=atlas.palette(client,{'minecraft:'+str(p) for p in palette if p!='air'})
            color=np.zeros((len(palette),3),np.float32)
            for i,n in enumerate(palette):
                if n!='air':color[i]=stock['minecraft:'+str(n)]
            for n in mc:
                rx,rz=map(int,atlas.REGION.fullmatch(n).groups());x,z=rx*512,rz*512;key=(x,z)
                # Slice exact raw native height, with one-cell neighbor halo; not a planned footprint.
                def slice_global(x0,z0,size,source,fill):
                    a=np.full((size,size),fill,dtype=source.dtype);sx=x0-int(offset[0]);sz=z0-int(offset[1])
                    l=max(0,sx);r=min(source.shape[1],sx+size);t=max(0,sz);b=min(source.shape[0],sz+size)
                    if r>l and b>t:a[t-sz:b-sz,l-sx:r-sx]=source[t:b,l:r]
                    return a
                patch=slice_global(x-1,z-1,514,ys,EMPTY);v=patch[1:-1,1:-1].astype(np.float32);occupied=v!=EMPTY
                if key not in tiles:tiles[key]={'tile':[x,z]}
                if not np.any(occupied):need('new' in tiles[key],'empty new macro tile');continue
                old=np.asarray(Image.open(BytesIO(b64decode(tiles[key]['new']))).convert('RGBA')).copy() if 'new' in tiles[key] else np.zeros((512,512,4),np.uint8)
                need(not np.any(old[:,:,3][occupied]),'macro raster overlaps original top occupancy')
                def neighbor(a):return np.where(a==EMPTY,v,a)
                gx=(neighbor(patch[1:-1,2:])-neighbor(patch[1:-1,:-2]))*.5
                gz=(neighbor(patch[2:,1:-1])-neighbor(patch[:-2,1:-1]))*.5
                shade=np.clip(.93+(-gx-gz)*.055,.57,1.25)
                kinds=slice_global(x,z,512,cap,0);rgb=np.clip(np.rint(color[kinds]*shade[:,:,None]),0,255).astype(np.uint8)
                old[occupied,:3]=rgb[occupied];old[occupied,3]=255;tiles[key]['new']=png(old)
        need(len(tiles)==84 and sum(counts.values())==12720209,'unexpected combined exact macro native census')
        data['tiles']=[tiles[k] for k in sorted(tiles)];data['counts']['new']=dict(counts);data['sources']['new']=MACRO
        data['macroNewTerrainColumns']=8504171;data['macroRouteProofPending']=route_proof is None;data['geometrySourceWater']=228
        if route_proof is not None:
            route=json.loads(route_proof.read_bytes());need(route['archive']==MACRO and route['actualUnsupportedFallsOverThree']==0 and route['actualNewFreeEdgeD8Probes']==62023384 and route['priorSignedDistancesExactlyPreserved']==42 and route['priorHabitatHomeDistancesExactlyPreserved']==144 and route['priorBroadDestinationDistancesExactlyPreserved']==18 and route['runtimeActivated'] is False,'wrong macro route evidence');data['macroRouteProofPending']=False
        template=Path(__file__).with_name('wet_seventy_two_atlas.html').read_text();template=template.replace('Mapa de bloques reales, no una captura del cliente. Sistemas de juego aún en revisión.','Mapa de bloques reales · ampliación continental · sistemas de juego aún en revisión.')
        template=template.replace("DATA.tiles.length+' regiones · 24 hunt beds en cada reino'","DATA.tiles.length+' regiones · 24 hunt beds por reino'+(DATA.macroRouteProofPending?' · rutas en verificación':'')")
        need(template.count('__ORIGINS_DATA__')==1,'wrong atlas template')
        with out.open('x',encoding='utf-8') as f:f.write(template.replace('__ORIGINS_DATA__',json.dumps(data,separators=(',',':')).replace('</','<\\/')))
    finally:previous.opts=prior;textures.TOP_NAMES=saved_top;textures.TINT=saved_tint
    return {'geometry':MACRO,'oldNativeBase':LANDMARK,'regionTiles':84,'realmCounts':dict(counts),'nativeTopNewColumns':8504171,'modeColumns':{'old':sum(data['counts']['old'].values()),'new':sum(counts.values())},'nativeStockTopMaterialProof':h(proof.read_bytes()),'routeProofPending':route_proof is None,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base_html','previous_archive','landmark','macro','raster_path','proof','client','mask','out'):p.add_argument(k,type=Path)
    p.add_argument('--route-proof',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
