"""Stock-free actual Blender old/new studio comparison with true 16px diagnostic projections."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def compose(old,new,out):
    if out.exists():raise FileExistsError(out)
    board=Image.new('RGB',(1250,420),'#30383e');d=ImageDraw.Draw(board)
    f=lambda n,b=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
    d.text((18,12),'ROOTWEAVE SHEARS / Curved bypass jaw',font=f(24,True),fill='#f5ecd4')
    d.text((18,46),'Original old/new cuboids and textures · offline orthographic Blender studio · no in-client render',font=f(13),fill='#c4d6cf')
    views=[('Earlier X-shaped front',old/'front.png'),('Curved front',new/'front.png'),
           ('Curved oblique',new/'oblique-right.png'),('Curved rear',new/'rear.png')]
    for i,(label,path) in enumerate(views):
        x=18+i*309;y=80
        d.rectangle((x,y,x+286,y+319),fill='#404850',outline='#59666e')
        im=Image.open(path).convert('RGBA');q=im.resize((252,252),Image.Resampling.LANCZOS)
        board.paste(q,(x+17,y+11),q);d.text((x+12,y+269),label,font=f(13,True),fill='#f2e6cd')
        for j,bg in enumerate(('#20242a','#e3ded2')):
            small=im.resize((16,16),Image.Resampling.LANCZOS)
            tile=Image.new('RGB',(24,24),bg);tile.paste(small,(4,4),small);board.paste(tile,(x+12+j*30,y+290))
        d.text((x+80,y+293),'16px studio projection',font=f(10),fill='#c4d6cf')
    board.save(out)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','out'):p.add_argument(k,type=Path)
    a=p.parse_args();compose(a.old,a.new,a.out)
