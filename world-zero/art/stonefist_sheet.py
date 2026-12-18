"""Assemble the truthful exact-model studio contact sheet and flat icon sizes."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO
import sys,json
from PIL import Image,ImageDraw,ImageFont
from stonefist_gauntlets import I

package,renders,out=map(Path,sys.argv[1:])
r=json.loads((renders/'Review-Evidence.json').read_text())
sha=lambda b:sha256(b).hexdigest()
assert sha(package.read_bytes())==r['archive']
for name,checksum in r['images'].items():assert sha((renders/(name+'.png')).read_bytes())==checksum
with ZipFile(package) as z:sprite=Image.open(BytesIO(z.read(I))).convert('RGBA')
im=Image.new('RGB',(1180,1050),'#15171a');d=ImageDraw.Draw(im)
font=lambda bold,n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def txt(x,y,label,n=16,bold=False,fill='#e1d5c3'):
    d.text((x,y),label,font=font(bold,n),fill=fill)
txt(32,20,'STONEFIST GAUNTLETS',39,True)
txt(34,73,'GEODUDE  /  GUARDIAN  /  F001 · ORIGINAL PIXEL ATLAS & EDITABLE VOXEL ART',16,True,'#c89c71')
for n,title,x,y in (('prior-quarter','Archived visual • two small held boxes',30,115),
                    ('quarter','New • fractured stone ridges',600,115),
                    ('reverse','New • wrapped reverse',30,502),
                    ('held-scale','New • display transform + 4 px reference cube',600,502)):
    d.rounded_rectangle((x,y,x+548,y+369),radius=9,fill='#23262b')
    fg=Image.open(renders/(n+'.png')).convert('RGBA');fg.thumbnail((500,335),Image.Resampling.LANCZOS)
    im.paste(fg,(x+(548-fg.width)//2,y+15),fg)
    txt(x+17,y+339,title,17,True)
txt(32,900,'Inventory sprite',21,True)
for k,(side,paint,label) in enumerate(((32,'#303236','32 px'),(16,'#e1d9cb','16 px'),(16,'#303236','16 px'))):
    x=240+k*104
    d.rounded_rectangle((x-3,886,x+89,976),radius=5,fill=paint)
    scaled=sprite.resize((side,side),Image.Resampling.NEAREST)
    for n,offset in ((side,7),(64,25)):
        icon=scaled.resize((n,n),Image.Resampling.NEAREST)
        if n==side:
            im.paste(icon,(x+4,896),icon)
        else:
            im.paste(icon,(x+22,906),icon)
    txt(x,978,label,14)
txt(594,907,'Historical art alias retained • iron_ingot / CMD 423200',17,True)
txt(594,940,'Scale reference and Blender lighting only; no Minecraft client or gameplay.',14)
im.save(out,format='PNG',optimize=True)
