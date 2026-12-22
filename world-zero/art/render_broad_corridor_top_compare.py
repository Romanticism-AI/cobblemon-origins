"""Actual decoded top-block comparison, stock texture means and relief only."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json,sys
from PIL import Image,ImageDraw,ImageStat
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','continental','platform','qa','zapdos','moltres')]
from mid_corridor_landform_infill import BASE,SITES,opts,region,FLORA
from verify_broad_corridor_landforms import FULL
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
def h(v):return sha256(v).hexdigest()
def top(z,bounds):
    xa,xb,za,zb=bounds;out={};cache={}
    for cz in range(za//16,zb//16+1):
        for cx in range(xa//16,xb//16+1):
            n=region(cx,cz)
            if n not in z.namelist():continue
            if n not in cache:cache[n]=records(z.read(n))
            p=cache[n].get(cx%32+32*(cz%32))
            if p is None:continue
            for (x,y,z0),m in parse_chunk(payload(p),cx,cz,**opts(cx,cz)).items():
                X,Z=cx*16+x,cz*16+z0
                if xa<=X<=xb and za<=Z<=zb and m not in FLORA and y>out.get((X,Z),(-999,''))[0]:out[X,Z]=(y,m)
    return out
def colors(client):
    cache={};aliases={'snow_block':'snow','spruce_log':'spruce_log_top','spruce_log[axis=x]':'spruce_log','stripped_spruce_log':'stripped_spruce_log_top',
                      'basalt':'basalt_top','blackstone':'blackstone_top','deepslate':'deepslate_top','podzol':'podzol_top','smithing_table':'smithing_table_top','water':'water_still'}
    def get(material):
        if material in cache:return cache[material]
        name=material.removeprefix('minecraft:');tex=aliases.get(name,name)
        data=client.read('assets/minecraft/textures/block/'+tex+'.png');im=Image.open(BytesIO(data)).convert('RGBA').crop((0,0,16,16))
        px=[p for p in im.getdata() if p[3]>=128];c=tuple(sum(p[i] for p in px)/len(px) for i in range(3));tint={'spruce_leaves':(97/255,153/255,97/255),'water':(63/255,118/255,228/255)}.get(name,(1,1,1))
        cache[material]=tuple(round(v*t) for v,t in zip(c,tint));return cache[material]
    return get
def panel(native,bounds,palette):
    xa,xb,za,zb=bounds;im=Image.new('RGB',(xb-xa+1,zb-za+1),(18,35,44));pix=im.load()
    for (x,z),(y,m) in native.items():
        dx=native.get((x+1,z),(y,m))[0]-native.get((x-1,z),(y,m))[0];dz=native.get((x,z+1),(y,m))[0]-native.get((x,z-1),(y,m))[0]
        factor=max(.52,min(1.35,1+.045*dx-.035*dz))
        pix[x-xa,z-za]=tuple(max(0,min(255,round(c*factor))) for c in palette(m))
    return im
def render(base,candidate,client,out):
    assert(h(base.read_bytes()),h(candidate.read_bytes()),h(client.read_bytes()))==(BASE,FULL,CLIENT)
    out.mkdir();receipt={}
    with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(client) as c:
        palette=colors(c)
        for realm,cfg in SITES.items():
            bb=cfg['bounds'];p0,p1=top(a,bb),top(b,bb)
            assert p0.keys()<=p1.keys() and all(p1[p]==v for p,v in p0.items())
            left,right=panel(p0,bb,palette),panel(p1,bb,palette)
            # Same absolute coordinate frame and scale. No resampled
            # fabricated silhouette; native columns drawn directly.
            w,h0=left.size;page=Image.new('RGB',(2*w+38,h0+72),(13,23,30));dr=ImageDraw.Draw(page)
            dr.text((9,8),cfg['name'],fill=(230,238,235))
            dr.text((9,28),'Exact parent: narrow native corridor',fill=(160,185,193))
            dr.text((w+29,28),'Exact broad native infill candidate',fill=(160,185,193))
            page.paste(left,(9,49));page.paste(right,(w+29,49))
            dr.text((9,h0+53),'Same 1 block / pixel, stock texture mean with native height shading; OFF / visual HOLD.',fill=(180,195,199))
            path=out/(realm+'-before-after.png');page.save(path)
            receipt[realm]={'newActualTopColumns':len(p1)-len(p0),'oldActualTopColumnsExact':len(p0),'imageSha256':h(path.read_bytes()),'bounds':bb}
    (out/'Broad-Corridor-Top-Review.json').write_text(json.dumps({'parent':BASE,'candidate':FULL,'sourceClientTextureArchive':CLIENT,'nativeClient':False,'visualApproval':False,'realms':receipt},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args()))
