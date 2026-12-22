"""Original sprites only, 1x on contrasting backgrounds plus enlarged pixel clusters."""
from argparse import ArgumentParser
from pathlib import Path
import json

from PIL import Image, ImageDraw, ImageFont
from export import HERE, IDENTITIES, artwork, tile, alpha_shape

def render(path):
    if path.exists(): raise FileExistsError(path)
    studies=json.loads((HERE/'manual.json').read_text())['studies']
    out=Image.new('RGB',(960,580),'#232b31');d=ImageDraw.Draw(out)
    font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
    d.text((28,18),'ORIGINS | Regional provisions',font=font(24,True),fill='#f9eacc')
    d.text((28,52),'Original literal 16 × 16 pixel studies · unmounted visual review',font=font(13),fill='#c4d6d3')
    for i,s in enumerate(studies):
        im=artwork(s);x=28+(i%3)*310;y=86+(i//3)*239
        d.rectangle((x,y,x+286,y+218),fill='#303940',outline='#607078')
        d.text((x+11,y+10),s['name'],font=font(16,True),fill='#f8f1da')
        d.text((x+11,y+35),s['realm']+' · '+', '.join('Q'+str(v) for v in IDENTITIES[s['key']][4]),
               font=font(12),fill='#c0cfce')
        tile(out,im,x+11,y+62,'#40474f',scale=8)
        d.text((x+166,y+68),'true 1×',font=font(12,True),fill='#e5e9d9')
        tile(out,im,x+164,y+91,'#22252d');tile(out,im,x+196,y+91,'#e2dfd0')
        d.text((x+166,y+133),'silhouette',font=font(12),fill='#c5d9d5')
        tile(out,alpha_shape(im,'#f3e7c5'),x+164,y+154,'#22252d')
        tile(out,alpha_shape(im,'#3e454a'),x+196,y+154,'#e2dfd0')
        d.text((x+166,y+188),'no live mount',font=font(10),fill='#b5c9c5')
    out.save(path)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);render(p.parse_args().out)
