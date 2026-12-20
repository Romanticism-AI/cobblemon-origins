"""Render matched exact region overview from the ecology diagnostic NPZ."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

COLORS=np.array([(105,108,115),(116,111,101),(59,78,41),
                 (219,232,241),(176,165,157),(112,121,133)],dtype=float)
X0,Z0=-1536,-2560

def panel(height,source,materials):
    colors=COLORS[np.clip(materials,0,5)]
    colors=np.clip((1+.003*(height.astype(float).clip(69,170)-114))[...,None]*colors,0,255)
    colors[(source<0)&(height!=-1024)]=[140,114,96]
    colors[height==-1024]=[20,30,44]
    return Image.fromarray(colors.astype(np.uint8),'RGB')

def draw(fields,out):
    with np.load(fields) as f:
        height,source,cap,anchors=[f[n] for n in 'HKCA']
    base=panel(height,source,source);after=panel(height,source,cap)
    d=ImageDraw.Draw(after)
    for x,_,z in anchors:
        x-=X0;z-=Z0
        d.ellipse((x-2,z-2,x+2,z+2),fill='#12341e')
    board=Image.new('RGB',(1024,544));board.paste(base,(0,32));board.paste(after,(512,32))
    d=ImageDraw.Draw(board)
    d.text((12,10),'EXACT BEFORE // raw substrate',fill='white')
    d.text((526,10),'PROPOSED // Whiteout Lee Ecotones',fill='white')
    for i in range(0,512,64):
        for j in (0,512):
            d.line((j+i,32,j+i,544),fill='#45474c');d.line((j,32+i,j+512,32+i),fill='#45474c')
            d.text((j+i+1,33),str(i+X0),fill='white');d.text((j+1,33+i),str(i+Z0),fill='white')
    board.save(out)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fields',type=Path);p.add_argument('out',type=Path)
    draw(**vars(p.parse_args()))
