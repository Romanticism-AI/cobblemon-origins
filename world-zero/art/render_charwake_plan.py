"""Exact Charwake regional plan crop from compiler diagnostic arrays."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw

RGB=np.array(((78,77,78),(137,86,74),(113,111,99),(51,47,53),(82,74,70),
              (110,112,113),(117,90,79),(61,61,65),(69,91,44)),dtype=float)
def panel(h,m):
    rgb=RGB[np.clip(m,0,len(RGB)-1)]
    shade=np.clip((h.astype(float)-131)*.009,-.25,.30)
    rgb=np.clip(rgb*(1+shade[...,None]),0,255).astype(np.uint8)
    rgb[m==-1]=(20,27,35)
    return Image.fromarray(rgb,'RGB')

def draw(fields,out):
    with np.load(fields) as f:
        h0,h1,k0,k1=(f[n] for n in ('oldHeight','newHeight','oldMaterial','newMaterial'))
    img=Image.new('RGB',(1024,559),'#192130')
    img.paste(panel(h0,k0),(0,38));img.paste(panel(h1,k1),(512,38))
    fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    d=ImageDraw.Draw(img);d.text((13,9),'EXACT NATIVE BASELINE',fill='#dbe4e8',font=ImageFont.truetype(fontpath,14))
    d.text((524,9),'CHARWAKE HIGHLANDS | PROPOSED',fill='#dbe4e8',font=ImageFont.truetype(fontpath,14))
    for i in range(0,512,64):
        for j in (0,512):
            for x,y,v in ((j+i+1,42,i-512),(j+1,43+i,i+1536)):
                d.text((x,y),str(v),fill='#cfcfd7')
    img.save(out)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fields',type=Path);p.add_argument('out',type=Path)
    draw(**vars(p.parse_args()))
