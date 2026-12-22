"""Isolated hand-pixel Tier I/II Herbalist shears visual studies; never mounts a model."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from io import BytesIO
import json
import re
from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
ART=HERE.parent;WORLD=ART.parent
sys.path.insert(0,str(ART))
from starter_tool_sprites import art16
from pixel_studio_seed import glyph
from pixel_studio_tools_specimens import DAILY_STUDIES

CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
PINS={
 'realm_harvest.py':'e0960bc80a76f7df462182703718e16fe319838897a20cb7fd768c04ae42391f',
 'canonical_stormfern.py':'94333d29bb51e2599a0cb25f3c7305d186d932b5a5e4a22a0856a535268ad77b',
 'wildlife/stormlee_herbalist_tier2.py':'5315b72532315811c9654cbdbd63ad17f53a119de26e5d054c71f30fdda95fe7',
 'art/starter_tool_sprites.py':'7850493a14012aa7c9056f16066b4e49629fc3cefe3c003dccde94d282ddb191',
 'art/pixel_studio_tools_specimens.py':'cad1a208db32076fe2d2d56a6806721077ff576dc0a9d89f844ec83ee73e882c',
 'art/rootweave-shears-review/pixels.json':'d82cfcd7c80609a2e92aade6cedafa483e6fcf74b31b32d5d76464e425c37888',
}
IDS={
 'stormkeeper_shears':{'name':'Stormkeeper Shears','tier':1,'carrier':'minecraft:shears','cmd':423230,
                     'marker':'origins_realm_harvest:{realm:2,tier:1,tool:1b}','scope':'original Tier I'},
 'rootweave_shears':{'name':'Rootweave Shears','tier':2,'carrier':'minecraft:shears','cmd':423274,
                   'marker':'origins_herbalist_tier2:{realm:2,tier:2,issued:1b,owner:$(owner)}',
                   'scope':'private OFF owner-bound qualification only'},
}
DECISIONS={
 'stormkeeper_shears_16':'New optional compact diagonal shears with clear paired loop voids. Keep previous art; held geometry may differ in jaw angle.',
 'rootweave_shears_16':'New optional curved bypass silhouette with open handles; resembles curved pliers at 1x. Retain previous candidate until independent review.',
 'rootweave_shears_32':'Separately drawn curved edge and shorter hooked counter jaw, thicker root grips. Reads as secateurs better than prior generic X in enlarged view; exact held model needs separate congruence review; no replacement.',
}

def need(x,m):
    if not x:raise ValueError(m)

def digest(raw):return sha256(raw).hexdigest()
def png(image):
    out=BytesIO();image.save(out,format='PNG',compress_level=9);return out.getvalue()

def identity():
    for rel,sha in PINS.items():
        need(digest((WORLD/rel).read_bytes())==sha,'exact identity/comparator source changed: '+rel)
    t=(WORLD/'canonical_stormfern.py').read_text()
    need("TOOL='minecraft:shears[custom_model_data=423230,custom_data~{"+IDS['stormkeeper_shears']['marker']+"}]'" in t,'Tier I native marker changed')
    t=(WORLD/'wildlife/stormlee_herbalist_tier2.py').read_text()
    need("CMD=423274" in t and "NAME='Rootweave Shears'" in t and
         "PROVENANCE='origins_herbalist_tier2'" in t and
         'realm:2,tier:2,issued:1b,owner:$(owner)' in t and
         "spec=f'minecraft:shears[custom_model_data={CMD}" in t,'Tier II owner-qualified native command changed')

def paint(s):
    size=s['size'];pal=s['palette']
    need(size in (16,32) and 6<=len(pal)<=9 and all(re.fullmatch('[a-f0-9]{6}',v) for v in pal.values()),'bad hand palette/size')
    im=Image.new('RGBA',(size,size));rows=set()
    for x,y,run in s['runs']:
        need(1<=x and x+len(run)<=size-1 and 1<=y<size-1 and y not in rows and set(run)<=set(pal)|{'.'},'clipped or invalid authored row')
        rows.add(y)
        for i,c in enumerate(run):
            if c!='.':im.putpixel((x+i,y),tuple(bytes.fromhex(pal[c]))+(255,))
    p={(x,y) for y in range(size) for x in range(size) if im.getpixel((x,y))[3]}
    need(60<=len(p)<=400,'bad opaque count')
    seen={next(iter(p))};q=list(seen)
    for x,y in q:
        for n in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if n in p and n not in seen:seen.add(n);q.append(n)
    need(seen==p,'disconnected icon')
    return im

def old32():
    j=json.loads((ART/'rootweave-shears-review/pixels.json').read_text())
    need(j['model']==423274 and j['size']==32,'old review identity changed')
    im=Image.new('RGBA',(32,32))
    for y,(x,run) in enumerate(j['rows']):
        for dx,c in enumerate(run):
            if c!='.':im.putpixel((x+dx,y),tuple(j['palette'][c])+(255,))
    need(digest(im.tobytes())=='a1c0a3f4633bb55ff5230fe5bedb786e65283752deb955931b0675c325f0eb04','old hand pixels changed')
    return im

def old16(k):
    if k=='stormkeeper_shears':return art16(k)
    _,_,r,p,_=next(s for s in DAILY_STUDIES if s[0]==k)
    return glyph(r,p)

def stock(client):
    need(sha1(client.read_bytes()).hexdigest()==CLIENT,'not pinned official stock client')
    with ZipFile(client) as z:
        model=json.loads(z.read('assets/minecraft/models/item/shears.json'))
        need(model.get('textures',{}).get('layer0')=='minecraft:item/shears','stock shears model texture changed')
        raw=z.read('assets/minecraft/textures/item/shears.png')
        im=Image.open(BytesIO(raw)).convert('RGBA')
        need(im.size==(16,16),'stock item not native 16')
        return im,digest(raw)

def tile(out,im,x,y,bg,size):
    p=Image.new('RGB',(size+8,size+8),bg)
    a=im.resize((size,size),Image.Resampling.NEAREST) if im.size!=(size,size) else im
    p.paste(a,(4,4),a);out.paste(p,(x,y))

def shape(im):
    p=Image.new('RGBA',im.size,'#f7e9c4');p.putalpha(im.getchannel('A'));return p

def board(samples,*,originals=False):
    count=len(samples);w=26+count*177;h=370
    im=Image.new('RGB',(w,h),'#273037');d=ImageDraw.Draw(im)
    font=lambda n,b=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
    d.text((12,10),'ORIGINS / Herbalist tool silhouettes',font=font(21,True),fill='#f7e5c4')
    d.text((12,39),'Native pixel studies only. No item/held geometry change. True-size pixels below.',font=font(12),fill='#bcd0cb')
    for i,(name,source,art) in enumerate(samples):
        x=13+i*177
        d.rectangle((x,68,x+164,354),fill='#334049',outline='#526575')
        d.text((x+9,77),name,font=font(12,True),fill='#f6eddb')
        d.text((x+9,97),source,font=font(10),fill='#c5d2d0')
        tile(im,art,x+14,117,'#454954',112 if art.width==16 else 128)
        d.text((x+10,253),'native '+str(art.width)+'×'+str(art.height),font=font(10,True),fill='#e2e9d8')
        tile(im,art,x+10,271,'#21252c',art.width);tile(im,art,x+52,271,'#e0ddd1',art.width)
        tile(im,shape(art),x+100,271,'#21252c',art.width)
        if art.width==32:
            d.text((x+9,321),'16px projection (nearest)',font=font(9),fill='#cdd4ce')
            tile(im,art,x+125,320,'#454954',16)
        else:
            d.text((x+9,321),'1× shown without resizing',font=font(9),fill='#cdd4ce')
    return im

def export(client,zipfile,compare,original):
    need(not any(x.exists() for x in (zipfile,compare,original)),'refuse overwrite')
    identity();ref,refsha=stock(client)
    data=json.loads((HERE/'manual.json').read_text())['studies'];need(len(data)==3,'study count changed')
    art={f"{s['key']}_{s['size']}":paint(s) for s in data};need(set(art)==set(DECISIONS),'unknown identity/size')
    prev={'stormkeeper_shears_16':old16('stormkeeper_shears'),'rootweave_shears_16':old16('rootweave_shears'),'rootweave_shears_32':old32()}
    proof={'schema':'origins/herbalist-tier-sprite-review/1','reviewOnly':True,'stockClientSHA1':CLIENT,'stockShearsSHA256':refsha,
          'sourceSHA256':PINS,'manualSHA256':digest((HERE/'manual.json').read_bytes()),'identities':IDS,
          'issuedOrActivated':False,'heldGeometryChanged':False,'selectorChanged':False,'nativeClientVerified':False,'art':{}}
    with ZipFile(zipfile,'x') as z:
        def add(n,raw):
            e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
        for k,im in art.items():
            raw=png(im);add(f'Sprites/{k}.png',raw)
            proof['art'][k]={'spriteSHA256':digest(raw),'size':list(im.size),'opaque':im.getchannel('A').histogram()[255],
              'oldRGBA_SHA256':digest(prev[k].tobytes()),'decision':DECISIONS[k]}
        add('Manual.json',(HERE/'manual.json').read_bytes());add('Review-Only.json',(json.dumps(proof,indent=2,sort_keys=True)+'\n').encode())
    samples=[('Vanilla','stock reference',ref)]
    originals=[]
    for key in ('stormkeeper_shears_16','rootweave_shears_16','rootweave_shears_32'):
        title='Stormkeeper' if key.startswith('storm') else 'Rootweave'
        samples.extend([(title,'previous exact draft',prev[key]),(title,'new hand study',art[key])])
        originals.append((title,'Tier I / 16px' if title=='Stormkeeper' else 'Tier II / '+str(art[key].width)+'px',art[key]))
    board(samples).save(compare);board(originals,originals=True).save(original)
    return proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('client','zipfile','compare','original'):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.client,a.zipfile,a.compare,a.original)
