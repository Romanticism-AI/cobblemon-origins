"""Matched 32px/16px native pixel sheets; names hidden, answer key separate."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from signature_carry_sprites import art,baselines,ITEMS

def make(out,ref):
    out.mkdir()
    a=art()
    def raw(b,s):
        return Image.open(BytesIO(b)).convert('RGBA').resize((s,s),Image.Resampling.NEAREST)
    im=Image.new('RGB',(1060,963),'#16181b');d=ImageDraw.Draw(im)
    def caption(x,y,s,t=18,b=False,col='#e4dbcd'):
        d.text((x,y),s,fill=col,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',t))
    caption(26,18,'SIGNATURE SPRITES / BLIND READ',29,True)
    caption(28,56,'Same baseline and sampling per pair. Native sizes at left, 4× nearest-neighbor at right.',15)
    # Deliberately mix sides; item names are only in the separate key.
    rows=[]
    answer={}
    for i,(_,_,_,name,_,mod,path,_) in enumerate(ITEMS,1):
        n=f'{i:02d}';prev=ref[mod]['bytes'];latest=a[path]
        l,r=(prev,latest) if i in (1,4) else (latest,prev)
        rows.append((n,l,r))
        answer[n]={'item':name,'A':'old' if i in (1,4) else 'new','B':'new' if i in (1,4) else 'old'}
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
    im.save(out/'Carry-Signatures-Blind-32-16.png',optimize=True)
    for state in ('Before','After'):
        separate=Image.new('RGB',(1050,331),'#18191d')
        pen=ImageDraw.Draw(separate)
        f=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
        pen.text((22,20),f'CARRY SIGNATURES / {state.upper()}',font=f(28),fill='#eadfce')
        for i,row in enumerate(ITEMS):
            x=22+i*251;b=ref[row[5]]['bytes'] if state=='Before' else a[row[6]]
            pen.rounded_rectangle((x,67,x+235,281),radius=7,fill='#292b30')
            pen.text((x+10,248),row[3],font=f(15),fill='#eadfce')
            for size,u in ((32,12),(16,154)):
                native=raw(b,size)
                large=native.resize((size*4,size*4),Image.Resampling.NEAREST)
                separate.paste(native,(x+u,76),native)
                separate.paste(large,(x+u,110),large)
        pen.text((22,298),'Native pixels above; 4× nearest-neighbor below. Flat pixel art, not a client screenshot.',
                 font=f(14),fill='#baab9a')
        separate.save(out/f'Carry-Signatures-{state}.png',optimize=True)

    (out/'Blind-Answer-Key.json').write_text(json.dumps(answer,indent=2)+'\n')

if __name__=='__main__':
    c=ArgumentParser(description=__doc__)
    for name in ('world','archive','registry','out'):c.add_argument('--'+name,type=Path,required=True)
    a=c.parse_args();make(a.out,baselines(a.world,a.archive,a.registry))
