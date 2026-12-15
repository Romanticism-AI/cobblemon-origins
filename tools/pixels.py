"""Compile inventory sprites from dedicated source cells with species-specific settings."""
import json,subprocess
from io import BytesIO
from PIL import Image
from trades import CAT,GEAR,SPEC
from cosmetics import NS,ROOT,rows
from models import write
from geometry import form
from functools import lru_cache

def plate(d,state='idle'):
    src=form(d,state)
    im=Image.new('P',(32,32))
    im.putpalette(bytes.fromhex(''.join(src['pal'])+'000000'))
    im.putdata(src['pic'])
    buf=BytesIO()
    im.save(buf,format='PNG',bits=4,transparency=15)
    return buf.getvalue()

@lru_cache(None)
def textures():
    art=ROOT/'content/sprites'
    keys=json.loads((art/'index.json').read_text())
    assert len(keys)==len(set(keys))==283
    assert all(CAT[k]['kind'] not in ('ring','pendant','relic') for k in keys)
    # Named material overrides are indexed by species rather than by catalogue order.
    sheets=[('14.webp','Pikachu Raichu Charmander Charmeleon Charizard Vulpix Ninetales Cyndaquil Quilava Typhlosion Empoleon Golbat Dewgong Gyarados Shellder Weavile Beldum Metang Metagross Chingling Togepi Togetic Togekiss Chandelure Lampent')]
    head=json.dumps(dict(keys=keys,items=CAT,parts={d['species']:d for d in rows('anatomy')}),separators=(',',':')).encode()+b'\n'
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
    ids=[430000+k for k in keys]
    stride=32*32*4
    assert len(set(ids))==len(ids)==283 and len(data.stdout)==stride*len(ids)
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
    result.update({g["model"]:plate(g) for g in GEAR})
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
