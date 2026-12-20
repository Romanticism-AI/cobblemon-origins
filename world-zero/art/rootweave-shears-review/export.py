"""Hand-authored Rootweave Shears flat study, no item registration or pack."""
from argparse import ArgumentParser
from hashlib import sha256,sha1
from io import BytesIO
from zipfile import ZipFile
import sys
from pathlib import Path
import json
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from pixel_studio_seed import glyph
from pixel_studio_tools_specimens import DAILY_STUDIES
from starter_tool_sprites import art16

def icon():
    data=json.loads((ROOT/'pixels.json').read_text())
    if data['size']!=32 or len(data['rows'])!=32 or data['model']!=423274:raise ValueError('review identity drifted')
    im=Image.new('RGBA',(32,32))
    for y,(start,pixels) in enumerate(data['rows']):
        if not 0<=start<=32-len(pixels):raise ValueError('row clipped')
        for x,p in enumerate(pixels,start):
            if p!='.':im.putpixel((x,y),(*data['palette'][p],255))
    points={(x,y) for x in range(32) for y in range(32) if im.getpixel((x,y))[3]}
    seen=set();unseen=[next(iter(points))]
    while unseen:
        x,y=unseen.pop()
        if (x,y) in seen or (x,y) not in points:continue
        seen.add((x,y));unseen.extend(((x+1,y),(x-1,y),(x,y+1),(x,y-1)))
    if points!=seen or len(points)!=337 or any(min(x,y,31-x,31-y)<2 for x,y in points):
        raise ValueError('silhouette disconnected, wrong count or margin')
    return im

def references():
    _,_,rows,palette,_=next(s for s in DAILY_STUDIES if s[0]=='rootweave_shears')
    return art16('stormkeeper_shears'),glyph(rows,palette)

def write(out,client=None):
    art=icon()
    art_hash=sha256(art.tobytes()).hexdigest()
    if art_hash!='a1c0a3f4633bb55ff5230fe5bedb786e65283752deb955931b0675c325f0eb04':
        raise ValueError('exact manual pixels drifted')
    tier1,old=references()
    samples=[('Tier I original',tier1),('Tier II old',old),('Tier II new',art)]
    slot=None
    if client is not None:
        if sha1(client.read_bytes()).hexdigest()!='30c73b1c5da787909b2f73340419fdf13b9def88':
            raise ValueError('exact stock Java 1.21.1 client asset required')
        with ZipFile(client) as z:
            samples.insert(0,('Vanilla',Image.open(BytesIO(z.read('assets/minecraft/textures/item/shears.png'))).convert('RGBA')))
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/container/generic_54.png'))).convert('RGBA').crop((7,17,25,35))
    out.mkdir(exist_ok=False,parents=True)
    art.save(out/'Rootweave-Shears-Review.png')
    im=Image.new('RGB',(104*len(samples),148),'#202833');d=ImageDraw.Draw(im)
    d.text((8,5),'Rootweave Shears | slot-size study, not a game screenshot',fill='white')
    for k,(label,original) in enumerate(samples):
        x=8+k*104;d.text((x,23),label,fill='white')
        for i,size in enumerate((16,32)):
            for j,bg in enumerate(('#c6c6c6','#363638')):
                a=x+j*43;y=40+i*45
                patch=original.resize((size,size),Image.Resampling.NEAREST)
                if slot is not None and j==0:
                    box=slot.resize((size+size//8,size+size//8),Image.Resampling.NEAREST)
                    im.paste(box,(a-size//16,y-size//16))
                else:im.paste(bg,(a-2,y-2,a+size+2,y+size+2))
                im.paste(patch,(a,y),patch)
    im.save(out/'Rootweave-Shears-Scale.png')
    (out/'review.json').write_text(json.dumps({'rgbaSha256':art_hash,'opaqueTexels':337,
        'minTransparentMargin':2,'previousTier2Sha256':sha256(old.tobytes()).hexdigest(),
        'tier1Sha256':sha256(tier1.tobytes()).hexdigest(),'exactStockSlot':slot is not None,
        'clientTested':False,'packMounted':False,'selectorChanged':False},indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);p.add_argument('--client',type=Path)
    a=p.parse_args();write(a.out,a.client)
