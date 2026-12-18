"""Compare unchanged model carry references to new native 16/32 icon silhouettes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
from zipfile import ZipFile
from hashlib import sha256
import json,sys
from signature_carry_sprites import ITEMS

asset,model,out=map(Path,sys.argv[1:])
info=json.loads((model/'Exact-Model-Witness.json').read_text())
im=Image.new('RGB',(1040,662),'#17191d');d=ImageDraw.Draw(im)
f=lambda s,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def label(x,y,text,size=17,b=False):d.text((x,y),text,fill='#e8dccb',font=f(size,b))
label(22,16,'EXISTING MODEL / REDRAWN INVENTORY SYMBOL',28,1)
label(24,55,'Same 3D carry identity, face UV and physical scale. Studio view only, not an equipped player.',15)
with ZipFile(asset) as z:
    for k,row in enumerate(ITEMS):
        name,mod,icon=row[3],row[5],row[6]
        x=22+(k%2)*505;y=91+(k//2)*263
        d.rounded_rectangle((x,y,x+484,y+239),radius=8,fill='#252830')
        label(x+14,y+11,name,19,1)
        p=(model/(mod+'.png')).read_bytes()
        assert sha256(p).hexdigest()==info['items'][mod]['image_sha256']
        ref=Image.open(BytesIO(p)).convert('RGBA');ref.thumbnail((218,171),Image.Resampling.LANCZOS)
        im.paste(ref,(x+20,y+42),ref)
        for sz,ox in ((32,235),(16,377)):
            exact=Image.open(BytesIO(z.read(icon))).convert('RGBA').resize((sz,sz),Image.Resampling.NEAREST)
            large=exact.resize((sz*3,sz*3),Image.Resampling.NEAREST)
            im.paste(exact,(x+ox,y+52),exact);im.paste(large,(x+ox,y+108),large)
            label(x+ox,y+209,f'{sz} px',13)
im.save(out,optimize=True)
