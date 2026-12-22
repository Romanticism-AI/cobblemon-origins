"""Render latest independent native forest belt, ruins and Ashen actual top state.
No synthetic pixels or claimed client visuals; preserves original HTML interaction."""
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
BASE='87bf53faadde241470911d17227096ebaffb24da02c7fe10050f87007b5a2f41'
PINS={
 'wet72-macro-forest-belts.zip':'a9ec28ad36d98a1839e73c754c6046ab36180d7b0de70f6714b9332912a8ec31',
 'macro-forest-belts-actual-top.npz':'682e337ad44b367508d42a771d9fd5b4e20f6b8fe9fe14886c2e0097e73c55eb',
 'macro-forest-belts-native.json':'a244c621d4c1d30aa5434538458c3792c962e7fc42c0976436cd9927ff77d6fe',
 'macro-forest-belts-topology.json':'10bc78fd611f20736c908035dd7cd18d93636118a827d4a8875b708748423bb6',
 'macro-forest-belts-codec.json':'c83afda771d84c1179a1008b2d76ec28e20742ecd5234e523dae29cae09708d4',
 'neutral-broken-index-v2-actual-top.npz':'4a2658287372744d7cb565c183d9ee4044c92d8679e47f6706aba3b0f99517b7',
 'neutral-broken-index-v2-topology.json':'ce0ba6dcd59edc6fd4d7e017c35ecedebe0de76413bd9162269fa466a7cadc5a',
 'ashen-deep-actual-top-delta.json':'270afabf2b3da216f1027c03bf2de9e323cc6fed645c2d3430a47cfd2fad4d4a',
 'macro-ground-gardens-v2-native.json':'c5ccb2d5045300e6b13453df9c6d832a88f4710e190121d59610d1bab61c25b4',
 'zapdos-storm-shelters-v2-native.json':'c93aef4ca1278ec27cd12d561ae25c7c9436bdb29ae6d303b64b57fcbf1d1d24',
 'wet72-macro-forest-understory.zip':'dcbc70a97b932f199d314ff53f271d9d7ee8af426766f369f10c4595eea72b6e',
 'macro-forest-understory-actual-top.npz':'907c63d2a2eac73632c306da14d27223ff0ac56730c913ab17dcd3e3b8b1421b',
 'macro-forest-understory-codec.json':'342132b302a1bc41bc1be9241c042f8946ce44d5e56d0c228f06ddc3f858bc8a',
 'macro-forest-understory-native.json':'52f4703bd8e06ff3492b56254e576f3cede045b0f6eedfe4495d13d57ec3a1eb',
 'macro-forest-understory-raw.json':'8f1ffc5cc3c56c33fc0c7f5141e6319fbca42b7ed2dfdfc7e6677affd7a430d7',
 'client.jar':'499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'}
FOREST=PINS['wet72-macro-forest-belts.zip'];GEOM=PINS['wet72-macro-forest-understory.zip']
def build(base,directory,out):
    m.atlas.verify(base,BASE)
    for name,sha in PINS.items():m.atlas.verify(directory/name,sha)
    j=lambda name:json.loads((directory/name).read_bytes())
    forest=j('macro-forest-belts-native.json');routes=j('macro-forest-belts-topology.json');codec=j('macro-forest-belts-codec.json')
    m.need(forest['archive']==routes['archive']==codec['archive']==FOREST and len(forest['trees'])==3120 and routes['actualNativeNewTreeVoxels']==491454,'wrong forest source')
    flora=j('macro-forest-understory-native.json');floraraw=j('macro-forest-understory-raw.json');floracodec=j('macro-forest-understory-codec.json')
    m.need(flora['archive']==floraraw['archive']==floracodec['archive']==GEOM and flora['base']==FOREST and floraraw['actualPassableFloraHosts']==13913 and floraraw['allPriorRoutesPreservedByOccupancyEquivalence'],'wrong understory source')
    routes_count=sum(v['exactMarkerToGateDistances'] for v in routes['combinedWetCaveTreeMacroRouteProof'].values())
    m.need(routes_count==1162 and all(v['otherReachabilityLoss']==0 for v in routes['combinedWetCaveTreeMacroRouteProof'].values()),'forest route proof failed')
    neutral=j('neutral-broken-index-v2-topology.json');ashen=j('ashen-deep-actual-top-delta.json')
    data=m.read_doc(base);m.need(data['sources']['new']=='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba','wrong source atlas')
    tiles={tuple(t['tile']):t for t in data['tiles']};images={}
    for k,t in tiles.items():
        if t.get('old')=='new':t['old']=t['new']
    def img(k):
        if k not in images:images[k]=np.array(Image.open(BytesIO(b64decode(tiles[k]['new']))).convert('RGBA'))
        return images[k]
    names={'minecraft:'+v['candidateState']['Name'].split(':')[-1] for v in ashen['rows']}
    sources=[]
    for f in ['macro-forest-understory-actual-top.npz','neutral-broken-index-v2-actual-top.npz']:
        with np.load(directory/f,allow_pickle=False) as z:values=tuple(z[k] for k in ('height','cap','offset','palette'))
        sources.append(values);names.update('minecraft:'+str(p) for p in values[3] if p!='air')
    saved_top,saved_tint=m.textures.TOP_NAMES,m.textures.TINT
    try:
        m.textures.TOP_NAMES={**saved_top,'water':'water_still','spruce_log':'spruce_log_top','oak_log':'oak_log_top','acacia_log':'acacia_log_top','grass_block':'grass_block_top'}
        m.textures.TINT={**saved_tint,'water':(.25,.58,.90),'spruce_leaves':(.46,.60,.43),'oak_leaves':(.54,.69,.37),'acacia_leaves':(.59,.66,.37)}
        stock=m.atlas.palette(directory/'client.jar',names)
    finally:m.textures.TOP_NAMES=saved_top;m.textures.TINT=saved_tint
    total=[]
    for ys,cap,offset,palette in sources:
        cols=np.zeros((len(palette),3),np.float32)
        for i,p in enumerate(palette):
            if p!='air':cols[i]=stock['minecraft:'+str(p)]
        def section(x0,z0,size,src,fill):
            a=np.full((size,size),fill,dtype=src.dtype);x=x0-int(offset[0]);z=z0-int(offset[1]);l=max(0,x);rr=min(src.shape[1],x+size);t=max(0,z);b=min(src.shape[0],z+size)
            if rr>l and b>t:a[t-z:b-z,l-x:rr-x]=src[t:b,l:rr]
            return a
        count=0
        for x,z in tiles:
            patch=section(x-1,z-1,514,ys,m.EMPTY);v=patch[1:-1,1:-1].astype(np.float32);occupied=v!=m.EMPTY
            if not occupied.any():continue
            old=img((x,z));m.need(np.all(old[:,:,3][occupied]==255),'new native column omitted from original atlas')
            neigh=lambda a:np.where(a==m.EMPTY,v,a)
            gx=(neigh(patch[1:-1,2:])-neigh(patch[1:-1,:-2]))*.5;gz=(neigh(patch[2:,1:-1])-neigh(patch[:-2,1:-1]))*.5
            shade=np.clip(.93+(-gx-gz)*.055,.57,1.25)
            rgb=np.clip(np.rint(cols[section(x,z,512,cap,0)]*shade[:,:,None]),0,255).astype(np.uint8)
            old[occupied,:3]=rgb[occupied];count+=int(occupied.sum())
        m.need(count==int((ys!=m.EMPTY).sum()),'incomplete raster');total.append(count)
    for row in ashen['rows']:
        x,z=row['x'],row['z'];k=x//512*512,z//512*512;a=img(k);m.need(a[z-k[1],x-k[0],3]==255,'Ashen delta outside prior footprint')
        a[z-k[1],x-k[0],:3]=np.rint(np.array(stock[row['candidateState']['Name']])*.93).astype(np.uint8)
    for k,a in images.items():tiles[k]['new']=m.png(a)
    def marker(name,realm,feet,detail,category='landmark'):data['access'].append(dict(name=name,realm=realm,feet=feet,detail=detail,category=category))
    with ZipFile(directory/'wet72-macro-forest-understory.zip') as gz:
        cell,_,_=geom(gz)
        def stand(p):return (dry(cell((p[0],p[1]-1,p[2]))) or cell((p[0],p[1]-1,p[2]))['Name'] in {'minecraft:terracotta','minecraft:yellow_terracotta','minecraft:cobblestone','minecraft:smooth_basalt','minecraft:stone_bricks','minecraft:polished_tuff','minecraft:tuff_bricks'}) and all(air(cell((p[0],p[1]+j,p[2]))) for j in (0,1))
        for name,g in sorted(forest['groves'].items()):
            X,Z=g['centerXZ'];roots=sorted(g['roots'],key=lambda v:((v[0]-X)**2+(v[2]-Z)**2,v));choice=None
            for x,y,z in roots[:12]:
                for dx,dz in ((2,0),(-2,0),(0,2),(0,-2),(3,0),(-3,0),(0,3),(0,-3)):
                    for dy in (0,-1,1,-2,2):
                        p=[x+dx,y+dy,z+dz]
                        if stand(p):choice=p;break
                    if choice:break
                if choice:break
            m.need(choice,'no exact dry forest marker '+name);marker(name,g['realm'],choice,f"{len(roots)} custom native trees; forest belt. Wildlife/resource authority still OFF.")
        for name,g in j('macro-ground-gardens-v2-native.json')['sites'].items():
            p=g['observer'];m.need(stand(p),'garden stance missing');marker(name,g['realm'],p,f"Lv{g['level']} proposed ecology {g['candidateRoot']}. Physical pocket only; spawn not activated.",'hunt_candidate');data['access'][-1]['level']=g['level']
        for name,g in j('zapdos-storm-shelters-v2-native.json')['sites'].items():
            for sp,c in g['candidateStaticSites'].items():
                p=c['observer'];m.need(stand(p),'shelter stance missing');marker(name,'zapdos',p,f"{g['role']}; proposed Lv{c['level']} {sp}, not activated.")
        p=neutral['actualCourtyard'];m.need(stand(p),'archive courtyard stance missing');marker('Broken Index','neutral',p,'Fractured Archive ruins and 16 native oak trees; exploration only.')
    data['sources']['new']=GEOM;data['woodlandPhysicalTrees']=4180;data['woodlandGroves']=21;data['forestRouteProof']=routes_count
    original=base.read_text();start='const DATA=';end=';\nconst Q=';prefix,tail=original.split(start,1);_,suffix=tail.split(end,1)
    with out.open('x',encoding='utf-8') as f:f.write(prefix+start+json.dumps(data,separators=(',',':')).replace('</','<\\/')+end+suffix)
    return dict(geometry=GEOM,forestNativeTrees=4180,correctedNewTrees=3120,nativePassableFloraHosts=13913,nativeTopColumns=sum(data['counts']['new'].values()),nativeRasterColumns=total,ashenDeltaColumns=len(ashen['rows']),exactNativeGateDistances=routes_count,visualApproval=False,runtimeActivated=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','directory','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
