"""Single-file interactive WebGL atlas. All 1024 sectors derive from world voxels.

No browser network dependencies or distributed vanilla texture assets. Original
16px material swatches approximate the block types in the actual save.
"""
import base64, io, json, zlib
import numpy as np
from PIL import Image
from lands import SIZE, HALF, LANDMARKS, REALMS, BOSSES
from cosmetics import ROOT

TILE=128
def b64(data):return base64.b64encode(data).decode('ascii')
def encoded(data):return b64(zlib.compress(data,4))
def image_uri(image,fmt,**kw):
    buf=io.BytesIO()
    image.save(buf,format=fmt,**kw)
    return 'data:image/'+fmt.lower()+';base64,'+b64(buf.getvalue())
COLORS={
 'air':'000000','stone':'858783','andesite':'898b86','deepslate':'51525b','tuff':'74786c',
 'diorite':'c1c2b9','calcite':'e1ded3','granite':'a47d6c','gravel':'a19c90','dirt':'826047',
 'coarse_dirt':'907052','rooted_dirt':'8c6c4e','grass_block':'76994f','podzol':'87613b',
 'moss_block':'5d773c','mud':'655650','clay':'a9b5b8','sandstone':'d3ba82','red_sandstone':'b8754d',
 'terracotta':'b77f65','orange_terracotta':'c87e4d','yellow_terracotta':'d6ab55','white_terracotta':'ded1ba',
 'brown_terracotta':'8c6752','snow_block':'eef2ee','packed_ice':'91c5de','blue_ice':'6daacb',
 'water':'447fa8','obsidian':'3d3549','basalt':'62616a','blackstone':'45434c','coal_block':'33363a',
 'stone_bricks':'96958e','mossy_stone_bricks':'849170','tuff_bricks':'747b71',
 'polished_blackstone_bricks':'55525c','prismarine_bricks':'79a6a0','dark_prismarine':'335c58',
 'cut_red_sandstone':'ca9367','smooth_red_sandstone':'c98a5e','smooth_stone':'a7a8a1',
 'spruce_planks':'9d7950','dark_oak_planks':'765236','oak_planks':'b7915d','acacia_planks':'b57854',
 'spruce_log':'69553e','dark_oak_log':'5c4637','oak_log':'7d6243','acacia_log':'82786e',
 'spruce_leaves':'385a40','oak_leaves':'577d3f','birch_leaves':'718c4d','dark_oak_leaves':'436439',
 'jungle_leaves':'3e713d','azalea_leaves':'507b42','flowering_azalea_leaves':'697a4d',
 'acacia_leaves':'85904a','mangrove_leaves':'527444','waxed_copper_block':'b47b53',
 'oxidized_cut_copper':'56968c','lantern':'e8b05b','sea_lantern':'d1efdd','shroomlight':'f0ad6c',
 'iron_ore':'8c8a81','copper_ore':'858783','amethyst_block':'8f68b5','gold_block':'e0bd57',
 'iron_block':'c0c4c1','raw_iron_block':'b09882','raw_gold_block':'bd9650','magma_block':'8f4d32',
}
def basecolor(k):
    if k in COLORS:return tuple(bytes.fromhex(COLORS[k]))
    for token,c in [('leaves','5b7d45'),('sandstone','c89467'),('blackstone','494650'),('deepslate','55545e'),
                    ('copper','6b9c87'),('stone','92938b'),('brick','887e70'),('log','795d42'),
                    ('planks','ad875a'),('ice','9bc9de'),('quartz','e2ddd2'),('light','f0cf8b'),
                    ('lantern','e3b15c'),('glass','8bc6d4'),('fern','658b49'),('grass','72984d')]:
        if token in k:return tuple(bytes.fromhex(c))
    return (142,126,102)
def swatch(k,face,seed):
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[:16,:16]
    rgb=np.broadcast_to(np.array(basecolor(k),dtype=float),(16,16,3)).copy()
    coarse=np.repeat(np.repeat(rng.normal(0,4,(8,8)),2,0),2,1)
    noise=coarse+rng.normal(0,2.5,(16,16))
    if k=='grass_block' and face==1:
        rgb[:]=basecolor('dirt')
        lip=3+(x[0]%5==0)+(x[0]%7==0)
        rgb[y<lip]=basecolor(k)
    if 'bricks' in k or 'tiles' in k:
        mortar=(y%4==0)|((x+(y//4%2)*4)%8==0)
        rgb[mortar]*=.73
        noise+=np.where(y%4==1,7,0)
    elif 'planks' in k:
        seam=(y%4==0)|((x+(y//4%2)*7)%16==0)
        rgb[seam]*=.65
        noise+=4*np.sin(x*.7+y*1.1)
    elif 'log' in k or 'stem' in k:
        if face==0:
            rgb[:]=basecolor(k)
            rings=np.maximum(np.abs(x-7.5),np.abs(y-7.5))
            noise+=9*np.sin(rings*2.2)+10*(rings<5)
        else:noise+=9*np.sin(x*1.5)+4*np.cos(x*.7+y*.4)
    elif 'leaves' in k:
        noise+=rng.choice([-14,0,9],size=(16,16),p=[.24,.52,.24])
        if 'flowering' in k:rgb[(x*5+y*7)%31==0]=(186,122,162)
    elif 'ice' in k or k=='water':
        noise+=4*np.sin(x*.6+y*.9)+3*np.cos(y*1.3-x*.2)
    elif 'ore' in k:
        spots=(rng.random((16,16))>.88)
        rgb[spots]=(175,125,82) if 'copper' in k else (185,158,135)
    elif k=='magma_block':
        rgb[(x*3+y*5)%11<2]=(236,142,55)
    elif 'snow' in k:noise*=.4
    elif 'sandstone' in k or 'terracotta' in k:noise+=2*np.sin(y*.8)
    return np.uint8(np.clip(rgb+noise[:,:,None],0,255))
def atlas(names):
    # two swatches per block: top and side. 1px duplicated gutter avoids bleed.
    cols=16; rows=(len(names)*2+cols-1)//cols; tile=18
    tex=np.zeros((rows*tile,cols*tile,3),np.uint8)
    for i,k in enumerate(names):
        for face in (0,1):
            n=i*2+face; a,b=(n%cols)*tile,(n//cols)*tile
            tex[b:b+tile,a:a+tile]=np.pad(swatch(k,face,i*31+face),((1,1),(1,1),(0,0)),mode='edge')
    return image_uri(Image.fromarray(tex),'PNG'),cols,rows

def export(build,blocks,ids,surface):
    assert blocks.shape==(128,SIZE,SIZE) and SIZE%TILE==0 and len(ids)<256
    names=list(ids)
    assert names[0]=='air' and all(ids[k]==i for i,k in enumerate(names))
    sectors=[]
    for z in range(0,SIZE,TILE):
        for x in range(0,SIZE,TILE):
            raw=np.ascontiguousarray(blocks[:,z:z+TILE,x:x+TILE]).tobytes()
            sectors.append(encoded(raw))
    assert len(sectors)==1024
    # Actual topmost block at a 16-block lattice; exact local geometry uses sectors.
    step=16; pos=np.minimum(np.arange(0,SIZE+1,step),SIZE-1)
    elev=(surface[np.ix_(pos,pos)]+49).astype('uint8')
    assert elev.shape==(257,257)
    relief=Image.open(build/'relief.png').convert('RGB').resize((2048,2048),Image.Resampling.LANCZOS)
    map_uri=image_uri(relief,'WEBP',quality=88,method=4)
    tex,cols,rows=atlas(names)
    sites=[]
    for d in LANDMARKS:
        x,y,z=d['pos']; r=d['r']; k=d['site']
        typ='Altar' if k=='altar' else 'Dungeon' if k in BOSSES else 'Bóveda' if d.get('extra')=='vault' else 'Coto' if d['hunt'] else 'Hábitat' if d.get('extra')=='wild' else 'Lugar'
        sites.append(dict(name=d['name'],x=x,y=y+1,z=z,realm=REALMS[r] if r<3 else 'Centro',type=typ,desc=d['desc']))
    data=dict(size=SIZE,tile=TILE,minY=48,maxY=175,keys=names,tiles=sectors,elev=encoded(elev.tobytes()),map=map_uri,atlas=tex,atlasCols=cols,atlasRows=rows,sites=sites)
    template=(ROOT/'tools/visor.html').read_text(encoding='utf8')
    assert template.count('/*WORLD_DATA*/')==1
    out=build/'ORIGINS-Visor-3D.html'
    out.write_text(template.replace('/*WORLD_DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')),encoding='utf8')
    print('3D viewer:',len(sectors),'independent sectors,',len(sites),'landmarks,',out.stat().st_size,'bytes',flush=True)
