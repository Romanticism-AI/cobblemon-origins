"""Native decoded top-state snapshots and exact map raster for new habitats."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from io import BytesIO
import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need,region
from macro_habitat_pools import BASE as ECOTONE,TOP
from offline_anvil import MACRO_HABITAT_POOLS,MACRO_HABITAT_SOURCES,macro_pool_columns
WET='654101c2306abc00f32a5e28db9e0a7a43e2f22692ce84063c2eeaa02dd2f907'
CAVE='630553dfb098f82cb521b12ec4ab51d2207fff45b27f96869a2f6cee7cc18f79'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
def delta(base,candidate,raster,out):
    need(h(raster.read_bytes())==TOP,'wrong exact source top raster');data={k:v for k,v in np.load(raster).items()};palette=list(data['palette']);palette.append('water');data['palette']=np.array(palette,dtype='U32');X,Z=map(int,data['offset']);T,C=data['height'],data['cap'];surfaces={};changed=0
    with ZipFile(base) as a,ZipFile(candidate) as b:
        A,B=[json.loads(q.read('geometry-receipt.json')) for q in (a,b)]
        for n in sorted(A['regions']):
            p,q=a.read(n),b.read(n)
            if p==q:continue
            pa,pb=records(p),records(q);rx,rz=map(int,n[9:-4].split('.'))
            for i in pa:
                if pa[i]==pb[i]:continue
                u,v=raw_states(pa[i]),raw_states(pb[i]);cx,cz=rx*32+i%32,rz*32+i//32;cols={k[::2] for k in u.keys()|v.keys() if u.get(k)!=v.get(k)};tops={}
                for (x,y,z),s in v.items():
                    if (x,z) in cols and y>tops.get((x,z),(-999,None))[0]:tops[x,z]=(y,s)
                need(tops.keys()==cols,'actual native top vanished')
                for (x,z),(y,s) in tops.items():
                    xx,zz=cx*16+x,cz*16+z;m=s['Name'].removeprefix('minecraft:');need(m in palette,'unknown native top material');need(data['owner'][zz-Z,xx-X]>0,'changed source top outside macro')
                    T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m);surfaces[xx,y,zz]=s;changed+=1
    np.savez_compressed(out,**data);return data,surfaces,changed
def render(base,wet,cave,raster,client,out):
    need(tuple(h(p.read_bytes()) for p in (base,wet,cave,client))==(ECOTONE,WET,CAVE,CLIENT),'wrong exact archive or stock texture source');out.mkdir();A,ws,wc=delta(base,wet,raster,out/'macro-habitats-actual-top.npz');B,cs,cc=delta(base,cave,raster,out/'macro-cave-actual-top.npz');surfaceWater={p for p,s in ws.items() if s=={'Name':'minecraft:water','Properties':{'level':'0'}}};expected={(x,spec[2],z) for spec in MACRO_HABITAT_POOLS for x,z in macro_pool_columns(spec)};need(surfaceWater==expected,'actual source top water differs');report={'actualWetArchive':WET,'actualCaveArchive':CAVE,'stockClientTextureArchive':CLIENT,'macroWaterTopRaster':h((out/'macro-habitats-actual-top.npz').read_bytes()),'macroCaveTopRaster':h((out/'macro-cave-actual-top.npz').read_bytes()),'actualSurfaceSourceWaterColumns':len(surfaceWater),'waterSurfaceStates':[{'xyz':p,'state':ws[p]} for p in sorted(surfaceWater)],'actualChangedWetColumns':wc,'actualChangedCaveIncludingWetColumns':cc,'images':{},'nativeClient':False,'visualApproval':False}
    with ZipFile(client) as stock:
        tex={}
        for m in A['palette']:
            if m=='air':continue
            n={'snow_block':'snow','basalt':'basalt_top','smooth_basalt':'smooth_basalt','water':'water_still'}.get(m,m)
            im=Image.open(BytesIO(stock.read('assets/minecraft/textures/block/'+n+'.png'))).convert('RGB').crop((0,0,16,16))
            if m=='water':
                # Stock grayscale water texture with reference biome-like tint
                # for map legibility; actual level=0 state is separately exact.
                t=np.asarray(im).astype(np.float32);t*=np.array([.24,.57,.97]);im=Image.fromarray(t.astype(np.uint8))
            tex[m]=im.resize((8,8),Image.Resampling.NEAREST)
        for name,x,z,d in [(s[0],s[1],s[3],A) for s in MACRO_HABITAT_POOLS]+[('Scoria Burrow',-1705,1905,B)]:
            X,Z=map(int,d['offset']);R=25;outim=Image.new('RGB',(51*8,51*8+32),(19,23,30));draw=ImageDraw.Draw(outim);draw.text((8,8),name+' | actual native top, 8 px/block',fill=(235,235,235));T=d['height'];C=d['cap'];p=d['palette']
            for dz in range(-R,R+1):
                for dx in range(-R,R+1):
                    xx,zz=x+dx-X,z+dz-Z;k=int(C[zz,xx]);m=str(p[k])
                    if m=='air':continue
                    outim.paste(tex[m],((dx+R)*8,(dz+R)*8+32))
            path=out/(name.lower().replace(' ','-')+'.png');outim.save(path);report['images'][name]={'sha256':h(path.read_bytes()),'centerXZ':[x,z],'actualTopCrop':True}
    (out/'Macro-Habitat-Actual-Top-Review.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','wet','cave','raster','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args()))
