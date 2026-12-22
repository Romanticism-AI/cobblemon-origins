"""Render independently verified neutral Archive land and Pith successor.
No route/region insertion is invented; marker feet are exact checked positions.
This remains a block-top review, not a native client image.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from base64 import b64decode
import json
from collections import Counter
import numpy as np
from PIL import Image
import macro_landmass_atlas as m

NEUTRAL='7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f'
PITH='cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1'
BASE_HTML='a435f9f5ad337f60fd89f1ab3642e2338fc4814a6c36a7b0f2b204d336ed88c1'
RASTER='b7d94c7e22b8afd57773963888a2ff0a664669d90588ad7e2b9a1b2cf0eef162'
RAW='47db9a33977e9e04cda7c6c915984595fb70b5cac2e1be79544be703c7ef310c'
TOPO='dca14776c13afdefcd8d04dd814afbe47f91b854d6a590290945a93fad0b943e'
PITH_PROOF='c78765ad2b174a03af1a797fd7c1fe2bc01cc27da09f4b45b50da970837542b2'
PITH_GLOBAL='8a0dc91b56088c9627e6d1a2c39b2b560c2423928876ba48fa79c9ecf59765ad'
NAMES={'1':'Archive Northern Terrace','2':'Archive Western Reach','3':'Archive Southern Verge'}

def build(base,neutral,pith,raster,raw,topo,pith_proof,pith_global,client,out):
    for p,h in ((base,BASE_HTML),(neutral,NEUTRAL),(pith,PITH),(raster,RASTER),(raw,RAW),(topo,TOPO),(pith_proof,PITH_PROOF),(pith_global,PITH_GLOBAL)):m.atlas.verify(p,h)
    r=json.loads(raw.read_bytes());q=json.loads(topo.read_bytes());f=json.loads(pith_proof.read_bytes());g=json.loads(pith_global.read_bytes())
    m.need(r['archive']==q['archive']==f['base']==g['base']==NEUTRAL and f['archive']==g['archive']==PITH and r['base']==m.MACRO and r['actualNeutralAddedTopRaster']==RASTER,'exact archive lineage')
    m.need(q['actualUnsupportedFallsOverThree']==0 and q['actualNeutralRootedColumns']==434732 and q['actualNeutralReachableColumns']==429245 and g['changedBoundaryDistances']==0 and g['exactLocalBoundaryPairs']==7225,'route proof')
    data=m.read_doc(base)
    m.need(data['sources']['new']==m.MACRO and data['macroRouteProofPending'] is False,'exact proven macro atlas required')
    with np.load(raster,allow_pickle=False) as z:ys,cap,offset,palette=(z[k] for k in ('height','cap','offset','palette'))
    occ=ys!=m.EMPTY
    m.need(ys.shape==cap.shape==(1180,1050) and tuple(offset)==(-650,-620) and occ.sum()==434732 and np.all(cap[occ]>0),'exact neutral native raster')
    m.need(Counter(str(palette[c]) for c in cap[occ])==r['actualNeutralMaterialCoverage'],'native palette counts')
    tiles={tuple(t['tile']):dict(t) for t in data['tiles']}
    for t in tiles.values():
        if t.get('old')=='new':t['old']=t['new']
    materials={'minecraft:'+str(v) for v in palette if str(v)!='air'}|{'minecraft:fern'}
    stock=m.atlas.palette(client,materials);colors=np.zeros((len(palette),3),np.float32)
    for i,n in enumerate(palette):
        if n!='air':colors[i]=stock['minecraft:'+str(n)]
    def section(x0,z0,size,src,fill):
        a=np.full((size,size),fill,dtype=src.dtype);x=x0-int(offset[0]);z=z0-int(offset[1])
        l=max(0,x);rr=min(src.shape[1],x+size);t=max(0,z);b=min(src.shape[0],z+size)
        if rr>l and b>t:a[t-z:b-z,l-x:rr-x]=src[t:b,l:rr]
        return a
    for key,t in tiles.items():
        x,z=key;patch=section(x-1,z-1,514,ys,m.EMPTY);v=patch[1:-1,1:-1].astype(np.float32);occupied=v!=m.EMPTY
        if not occupied.any():continue
        old=np.array(Image.open(BytesIO(b64decode(t['new']))).convert('RGBA'))
        m.need(not old[:,:,3][occupied].any(),'neutral raw overlaps old atlas')
        neigh=lambda a:np.where(a==m.EMPTY,v,a)
        gx=(neigh(patch[1:-1,2:])-neigh(patch[1:-1,:-2]))*.5
        gz=(neigh(patch[2:,1:-1])-neigh(patch[:-2,1:-1]))*.5
        shade=np.clip(.93+(-gx-gz)*.055,.57,1.25)
        rgb=np.clip(np.rint(colors[section(x,z,512,cap,0)]*shade[:,:,None]),0,255).astype(np.uint8)
        old[occupied,:3]=rgb[occupied];old[occupied,3]=255;t['new']=m.png(old)
    # Existing two Articuno support columns are unchanged in occupancy; exact
    # Pith Native proof establishes fern caps. Recolor only the two top cells.
    for (x,y,z),material in f['fourNativeBlocks']:
        if material!='minecraft:fern':continue
        key=(x//512*512,z//512*512);t=tiles[key]
        old=np.array(Image.open(BytesIO(b64decode(t['new']))).convert('RGBA'))
        m.need(old[z-key[1],x-key[0],3]==255,'existing Pith terrain column missing')
        old[z-key[1],x-key[0],:3]=np.rint(stock[material]).astype(np.uint8);t['new']=m.png(old)
    data['counts']['new']['neutral']+=434732;data['tiles']=[tiles[k] for k in sorted(tiles)]
    data['sources']['new']=PITH;data['neutralTerrainColumns']=434732;data['pithNativePlantVoxels']=4
    for k,v in q['actualNeutralExplorationMarkers'].items():
        data['access'].append({'realm':'neutral','name':NAMES[k],'category':'landmark','feet':v['feet'],'detail':f"{v['exactArchiveDrySteps']} dry steps from Archive · neutral landform, no settlement or spawn enabled."})
    data['access'].append({'realm':'articuno','name':'Meltwater Pith Beds','category':'resource_candidate','feet':[-1288,105,-441],'detail':'Two physical Pith plant hosts verified; harvest and Cook paid transactions remain OFF.'})
    template=Path(__file__).with_name('wet_seventy_two_atlas.html').read_text()
    template=template.replace('Mapa de bloques reales, no una captura del cliente. Sistemas de juego aún en revisión.','Mapa de bloques reales · Archive central y tres reinos · sistemas aún en revisión.')
    template=template.replace("for(const realm of ['articuno','zapdos','moltres'])","for(const realm of ['neutral','articuno','zapdos','moltres'])")
    template=template.replace("for(const r of ['all','articuno','zapdos','moltres'])","for(const r of ['all','neutral','articuno','zapdos','moltres'])")
    template=template.replace("const realms=filter?[realmName(filter)]:['Articuno','Zapdos','Moltres'];","const realms=filter?(filter==='neutral'?[]:[realmName(filter)]):['Articuno','Zapdos','Moltres'];")
    template=template.replace("Q('#distribution').textContent=mode==='new'?realms.map","Q('#distribution').textContent=mode==='new'&&filter==='neutral'?'Archive: neutral exploration terrain':mode==='new'?realms.map")
    template=template.replace("if(home)recenter(home,.34);","if(home)recenter(home,.34);else{const p=allPoints.find(p=>p.realm===r);if(p)recenter(p,.34);}")
    with out.open('x',encoding='utf-8') as f:f.write(template.replace('__ORIGINS_DATA__',json.dumps(data,separators=(',',':')).replace('</','<\\/')))
    return {'geometry':PITH,'previous':m.MACRO,'neutral':NEUTRAL,'counts':data['counts']['new'],'allNativeTopColumns':sum(data['counts']['new'].values()),'nativeRouteProof':TOPO,'pithGlobalProof':PITH_GLOBAL,'runtimeActivated':False,'visualApproval':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','neutral','pith','raster','raw','topo','pith_proof','pith_global','client','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
