"""Original-only available/recovering model views; no stock or terrain pixels."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

def compose(root,out):
    if out.exists():raise FileExistsError(out)
    b=Image.new('RGB',(1000,770),'#29343b');d=ImageDraw.Draw(b)
    f=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
    d.text((24,15),'RUSHWATER SILTBUD / resource states',font=f(23,True),fill='#f5e8ca')
    d.text((24,48),'One ripe bulb → cut crown, one signed stock unit. Original authored cubes, offline Blender review.',
         font=f(13),fill='#bfd3ce')
    for i,state in enumerate(('available','recovering')):
        y=80+i*336
        for j,(k,label) in enumerate((('threequarter','3/4 view'),('reverse','reverse'),('source_facing','source-facing concept'))):
            x=24+j*324
            d.rectangle((x,y,x+303,y+314),fill='#3a484f',outline='#5a6e74')
            im=Image.open(root/(state+'-'+k+'.png')).convert('RGBA');im=im.resize((275,275),Image.Resampling.LANCZOS)
            b.paste(im,(x+14,y+5),im)
            d.text((x+12,y+278),state.upper()+' / '+label,font=f(13,True),fill='#f2e7ca')
            d.text((x+12,y+297),('25 connected cuboids · 0.831 block' if i==0 else '9 connected cuboids · 0.210 block'),
                 font=f(11),fill='#bacdc4')
    d.text((24,751),'Neutral reference slab, not the native world. The stock fern and its collision remain unchanged.',
         font=f(11),fill='#b8cac5')
    b.save(out)
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();compose(a.root,a.out)
