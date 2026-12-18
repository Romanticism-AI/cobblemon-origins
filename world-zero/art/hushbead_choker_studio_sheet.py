"""Compose the exact offline rendered faces and independently authored icon sizes."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont
import sys
def sheet(archive,views,out):
    base=Image.new('RGB',(1224,620),'#263540')
    d=ImageDraw.Draw(base)
    d.text((29,22),'HUSHBEAD CHOKER',fill='#f3e5c7',font=ImageFont.load_default(size=34))
    d.text((31,68),'F015 · Misdreavus · Rogue / Necklace',fill='#c4d3d6',font=ImageFont.load_default(size=17))
    for i,(k,lab) in enumerate([('face','01   THREE ASYMMETRIC BEADS'),('reverse','02   GRAPHITE HORSESHOE'),('clasp','03   RAISED REAR FASTENING')]):
        dst=(26+i*300,101)
        d.rounded_rectangle((dst[0],101,dst[0]+285,496),radius=11,fill='#334753')
        im=Image.open(views/(k+'.png')).convert('RGBA')
        im.thumbnail((274,313),Image.Resampling.LANCZOS)
        base.paste(im,(dst[0]+(285-im.width)//2,130),im)
        d.text((dst[0]+13,461),lab,fill='#e7dec8',font=ImageFont.load_default(size=13))
    d.rounded_rectangle((929,101,1198,496),radius=11,fill='#334753')
    d.text((945,121),'Independent inventory sprites',fill='#e7dec8',font=ImageFont.load_default(size=14))
    with ZipFile(archive) as z:
        for n,y in [(32,169),(16,330)]:
            im=Image.open(BytesIO(z.read(f'icons/hushbead_choker_{n}.png'))).convert('RGBA')
            big=im.resize((108,108),Image.Resampling.NEAREST)
            base.paste(big,(959,y),big)
            base.paste(im,(1102,y+37),im)
            d.text((955,y+111),f'{n}px · enlarged and at actual size',fill='#e7dec8',font=ImageFont.load_default(size=12))
    d.text((30,524),'Blender studio from the exported Java model and exact texture atlas; not a Minecraft client capture.',fill='#d0d8d6',font=ImageFont.load_default(size=15))
    d.text((30,559),'A short graphite collar, a raised rear catch, and ash, wine and ink beads. No spell effect is built in.',fill='#aebdc3',font=ImageFont.load_default(size=14))
    d.text((30,584),'Unbound art candidate. No issue hooks, item predicate, gameplay behavior or client approval.',fill='#aebdc3',font=ImageFont.load_default(size=14))
    base.save(out)
if __name__=='__main__':sheet(*map(Path,sys.argv[1:]))
