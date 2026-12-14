"""Compile inventory sprites from dedicated source cells with species-specific settings."""
import json,subprocess
from io import BytesIO
from PIL import Image
from trades import CAT,GEAR
from cosmetics import NS,ROOT
from models import write
from functools import lru_cache

@lru_cache(None)
def textures():
    art=ROOT/'content/sprites'
    keys=json.loads((art/'index.json').read_text())
    assert len(keys)==len(set(keys))==283
    assert all(CAT[k]['kind'] not in ('ring','pendant','relic') for k in keys)
    head=json.dumps(dict(keys=keys,gear=GEAR,items=CAT)).encode()+b'\n'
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
    data=subprocess.run(['node',str(ROOT/'tools/forge.mjs')],input=raw,capture_output=True)
    if data.returncode:raise RuntimeError(data.stderr.decode())
    ids=[430000+k for k in keys]+[g['model'] for g in GEAR]
    stride=64*64*4
    assert len(set(ids))==len(ids)==1671 and len(data.stdout)==stride*len(ids)
    result={}
    for i,k in enumerate(ids):
        im=Image.frombytes('RGBA',(64,64),data.stdout[stride*i:stride*(i+1)])
        assert im.getbbox() and im.getextrema()[3]==(0,255)
        buf=BytesIO()
        im.save(buf,format='PNG',compress_level=6)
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
