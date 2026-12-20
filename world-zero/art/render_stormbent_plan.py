"""Matched Stormbent basin plan from exact Anvil-derived diagnostic arrays."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw

RGB=np.array(((122,128,134),(112,108,103),(58,89,52),(84,91,96),(102,106,112),
              (59,63,67),(158,159,171),(123,131,138),(137,103,90)),dtype=float)
CROP=(247,72,512,452)
def panel(h,m):
    rgb=RGB[np.clip(m,0,len(RGB)-1)]
    shade=np.clip((h.astype(float)-147)*.008,-.18,.20)
    rgb=np.clip(rgb*(1+shade[...,None]),0,255).astype(np.uint8)
    rgb[m==-1]=(20,27,35)
    return Image.fromarray(rgb,'RGB').crop(CROP)

def draw(fields,out):
    with np.load(fields) as f:
        h0,h1,k0,k1,trees=(f[n] for n in ('oldHeight','newHeight','oldMaterial','newMaterial','treeRoots'))
    a,b=panel(h0,k0),panel(h1,k1)
    d=ImageDraw.Draw(b)
    for x,_,z in trees:
        i,j=x-1536-CROP[0],z+1536-CROP[1]
        d.ellipse((i-2,j-2,i+2,j+2),fill='#183d23')
    w,h=a.size;w*=2;h*=2
    board=Image.new('RGB',(2*w+16,h+54),'#192130')
    board.paste(a.resize((w,h),Image.Resampling.NEAREST),(4,35))
    board.paste(b.resize((w,h),Image.Resampling.NEAREST),(w+12,35))
    fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    d=ImageDraw.Draw(board)
    d.text((12,7),'BEFORE | exact native plateau',fill='#dbe4e8',font=ImageFont.truetype(fontpath,17))
    d.text((w+23,7),'PROPOSED | Stormbent floodplain, dry bed',fill='#dbe4e8',font=ImageFont.truetype(fontpath,17))
    board.save(out)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fields',type=Path);p.add_argument('out',type=Path)
    draw(**vars(p.parse_args()))
