"""Compile inventory sprites from dedicated source cells with species-specific settings."""
import json,subprocess
from io import BytesIO
from PIL import Image
from trades import CAT,GEAR,SPEC
from cosmetics import NS,ROOT,rows
from models import write,palette
from heraldry import BOOK
from geometry import sculpt
from cosmetics import designs
from jewels import jewels
from functools import lru_cache

@lru_cache(None)
def textures():
    art=ROOT/'content/sprites'
    keys=json.loads((art/'index.json').read_text())
    assert len(keys)==len(set(keys))==283
    assert all(CAT[k]['kind'] not in ('ring','pendant','relic') for k in keys)
    # Named material overrides are indexed by species rather than by catalogue order.
    sheets=[('14.webp','Pikachu Raichu Charmander Charmeleon Charizard Vulpix Ninetales Cyndaquil Quilava Typhlosion Empoleon Golbat Dewgong Gyarados Shellder Weavile Beldum Metang Metagross Chingling Togepi Togetic Togekiss Chandelure Lampent')]
    mesh=[]
    for d in designs():
        colors=[c.hex() for c in palette(d)]
        mesh.append(dict(id=d['model'],kind=d['kind'],colors=colors,cubes=sculpt(d)))
        if d['kind']=='charm':
            code=int(d['series'])*10+int(d['stage'])
            for j,kind in enumerate(('ring','pendant','relic'),1):
                mesh.append(dict(id=430000+1000*j+code,kind=kind,colors=colors,cubes=jewels(d,kind)))
    head=json.dumps(dict(keys=keys,gear=GEAR,items=CAT,book=BOOK,mesh=mesh,parts={d["species"]:d for d in rows("anatomy")}),separators=(',',':')).encode()+b'\n'
    raw=bytearray(head)
    for j in range(14):
        with Image.open(art/f'{j}.webp') as sheet:
            m=4 if not j else 5
            assert sheet.size==(64*m,64*m) and sheet.mode=='RGBA'
            pixels=sheet.tobytes()
            for y in range(m):
                for x in range(m):
                    for v in range(64):
                        start=((y*64+v)*m+x)*256
                        raw.extend(pixels[start:start+256])
    by_species={v['s']:k for k,v in SPEC.items()}
    for page,names in sheets:
        names=names.split()
        assert len(set(names))==25
        with Image.open(art/page) as sheet:
            assert sheet.size==(320,320) and sheet.mode=='RGBA'
            pixels=sheet.tobytes()
            for pos,name in enumerate(names):
                y,x=divmod(pos,5)
                dest=len(head)+keys.index(by_species[name])*16384
                for v in range(64):
                    start=((y*64+v)*5+x)*256
                    raw[dest+v*256:dest+(v+1)*256]=pixels[start:start+256]
    data=subprocess.run(['node',str(ROOT/'tools/forge.mjs')],input=raw,capture_output=True)
    if data.returncode:raise RuntimeError(data.stderr.decode())
    ids=[430000+k for k in keys]+[g['model'] for g in GEAR]
    stride=32*32*4
    assert len(set(ids))==len(ids)==1671 and len(data.stdout)==stride*len(ids)
    result={}
    for i,k in enumerate(ids):
        im=Image.frombytes('RGBA',(32,32),data.stdout[stride*i:stride*(i+1)])
        assert im.getbbox() and im.getextrema()[3]==(0,255)
        buf=BytesIO()
        # Encode 15 opaque indices + one transparent index, without dithering.
        alpha=im.getchannel('A')
        opaque=im.convert('RGB')
        opaque.paste(opaque.getpixel(next((x,y) for y in range(32) for x in range(32) if alpha.getpixel((x,y)))),mask=alpha.point(lambda x:255-x),box=(0,0,32,32))
        indexed=opaque.quantize(colors=15,dither=Image.Dither.NONE)
        indexed.putpalette((indexed.getpalette()+[0]*48)[:48])
        indexed.paste(15,mask=alpha.point(lambda x:255-x),box=(0,0,32,32))
        indexed.save(buf,format='PNG',bits=4,transparency=15,compress_level=6)
        result[k]=buf.getvalue()
    assert len(set(result.values()))==len(result)
    return result

def icon(d):
    return textures()[430000+d['code']]

def export_sprites(z):
    rules=[]
    base={'parent':'item/generated','textures':{'layer0':'minecraft:item/echo_shard'}}
    for code,d in sorted(CAT.items()):
        path='item/sprite/'+str(code)
        write(z,'assets/'+NS+'/textures/'+path+'.png',icon(d))
        write(z,'assets/'+NS+'/models/'+path+'.json',dict(parent='minecraft:item/generated',textures=dict(layer0=NS+':'+path)))
        rules.append(dict(predicate=dict(custom_model_data=430000+code),model=NS+':'+path))
    write(z,'assets/'+NS+'/models/item/base/echo_shard.json',base)
    rules.append(dict(predicate=dict(custom_model_data=435000),model=NS+':item/base/echo_shard'))
    write(z,'assets/minecraft/models/item/echo_shard.json',dict(base,overrides=rules))
