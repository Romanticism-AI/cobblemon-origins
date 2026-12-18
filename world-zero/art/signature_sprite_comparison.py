"""Matched 32px/16px native pixel sheets; names hidden, answer key separate."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from signature_sprite_redraw import assets,reference,STONE,PEBBLE,WIND,STAGES,png

def make(out,ref):
    out.mkdir()
    a=assets()
    def raw(b,s):
        return Image.open(BytesIO(b)).convert('RGBA').resize((s,s),Image.Resampling.NEAREST)
    im=Image.new('RGB',(1060,934),'#16181b');d=ImageDraw.Draw(im)
    def caption(x,y,s,t=18,b=False,col='#e4dbcd'):
        d.text((x,y),s,fill=col,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',t))
    caption(26,18,'SIGNATURE SPRITES / BLIND READ',29,True)
    caption(28,56,'Same baseline and sampling per pair. Native sizes at left, 4× nearest-neighbor at right.',15)
    rows=(('01',ref['stonefist'],a[STONE]),('02',a[WIND+'.png'],ref['windfeather_idle']),('03',None,a[PEBBLE]))
    def card(x,y,b,mark):
        d.rounded_rectangle((x,y,x+489,y+174),radius=8,fill='#22242a')
        caption(x+15,y+10,mark,15,True)
        if b is None:
            caption(x+26,y+71,'No prior flat icon to compare',17,True,'#9b9b9a')
            caption(x+26,y+98,'The model atlas is not an inventory sprite.',13)
            return
        for size,cx in ((32,x+46),(16,x+96)):
            im0=raw(b,size);im.paste(im0,(cx,y+72),im0)
            caption(cx-3,y+129,f'{size} px',12)
        for size,cx in ((32,x+147),(16,x+304)):
            colors=('#34373c','#ded6c7') if size==16 else ('#34373c','#34373c')
            large=raw(b,size).resize((size*4,size*4),Image.Resampling.NEAREST)
            for j,bg in enumerate(colors[:2 if size==16 else 1]):
                bx=cx+j*79
                d.rounded_rectangle((bx,y+29,bx+large.width+8,y+large.height+37),radius=4,fill=bg)
                im.paste(large,(bx+4,y+33),large)
            if size==16:caption(cx+10,y+119,'16 px on dark and light',12)
    for k,(n,first,second) in enumerate(rows):
        y=108+k*210
        caption(27,y-17,'PAIR '+n,14,True,'#c4a785')
        card(27,y,first,'A');card(542,y,second,'B')
    caption(27,747,'FOUR DRAW STATES / NEW ART AT 16 & 32 PX',17,True)
    for i,stage in enumerate(STAGES):
        source=a[WIND+('' if stage=='idle' else '_'+stage)+'.png']
        x=27+i*254;d.rounded_rectangle((x,782,x+223,902),radius=7,fill='#292b30')
        for s,ox,scale in ((16,14,1),(32,46,1),(32,106,3)):
            patch=raw(source,s).resize((s*scale,s*scale),Image.Resampling.NEAREST)
            im.paste(patch,(x+ox,842-s*scale//2),patch)
        caption(x+13,879,stage,12)
    im.save(out/'Signature-Blind-32-16-Contact.png',optimize=True)
    (out/'Blind-Answer-Key.json').write_text(json.dumps({'01':{'item':'Stonefist Gauntlets','A':'old','B':'new'},
        '02':{'item':'Windfeather Bow','A':'new','B':'old'},
        '03':{'item':'Pebble Guard','A':'no flat sprite existed','B':'new'}},indent=2)+'\n')

if __name__=='__main__':
    c=ArgumentParser(description=__doc__)
    for name in ('world','stone','archive','registry','equipment','out'):c.add_argument('--'+name,type=Path,required=True)
    a=c.parse_args();make(a.out,reference(a.world,a.stone,a.archive,a.registry,a.equipment))
