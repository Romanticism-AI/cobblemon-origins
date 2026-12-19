"""Serialize explicitly drawn 32 px rows; no shape generation or interpolation."""
from pathlib import Path
import argparse
import json
import zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
LIGHT = '#8b8580'
DARK = '#2d2b33'
ORDER = ('ashford_pick','lullaby_microphone')

def image_of(design):
    rows, palette = design["grid"], design["palette"]
    if len(rows) != 32 or any(len(row) != 32 for row in rows):
        raise ValueError("Expected exactly 32 authored rows and columns")
    im = Image.new("RGBA", (32,32))
    im.putdata([(0,0,0,0) if c == '.' else tuple(
        bytes.fromhex(palette[c]))+(255,) for row in rows for c in row])
    bounds = im.getbbox()
    if not bounds or min(bounds[:2]) < 1 or max(bounds[2:]) > 31:
        raise ValueError("Missing sprite or unsafe edge contact")
    return im

def check_component(im):
    pts = {(x,y) for x in range(32) for y in range(32) if im.getpixel((x,y))[3]}
    pending = [next(iter(pts))]
    swept = set()
    while pending:
        x,y = p = pending.pop()
        if p in swept:
            continue
        swept.add(p)
        pending += [(x+i,y+j) for i in (-1,0,1) for j in (-1,0,1)
                    if (i or j) and (x+i,y+j) in pts and (x+i,y+j) not in swept]
    if swept != pts:
        raise ValueError(f"Detached pixels: {sorted(pts-swept)}")


def board(first, current, out):
    page=Image.new('RGB',(840,590),'#16191d')
    d=ImageDraw.Draw(page)
    def font(size, bold=False):
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold.ttf' if bold else '.ttf'),size)
    def text(x,y,s,sz,fill='#ece7da',bold=False):
        d.text((x,y),s,fill=fill,font=font(sz,bold))
    text(33,25,'O R I G I N S   /   A R T   S T U D Y',18,'#d9aa82',True)
    d.line((33,62,807,62),fill='#6a5c51',width=1)
    text(33,80,'Shape & materials',30,bold=True)
    text(33,122,'Earlier rejected pass vs. hand-painted redraw',15,'#bcb5ae')
    for n,k in enumerate(ORDER):
        x=33+398*n
        text(x,165,current[k]['title'],19,bold=True)
        for j,(data,label) in enumerate([(first,'Rejected'),(current,'New study')]):
            nx=x+j*194
            im=image_of(data[k])
            text(nx,195,label,13,'#d9aa82' if j else '#a59b95')
            for y,c in [(223,LIGHT),(377,DARK)]:
                d.rectangle((nx,y,nx+176,y+131),fill=c)
                big=im.resize((128,128),Image.Resampling.NEAREST)
                page.paste(big,(nx+1,y+2),big)
                d.rectangle((nx+132,y+50,nx+169,y+87),outline='#534c4d')
                page.paste(im,(nx+135,y+53),im)
        text(x,532,('Forged steel · copper collar · straight wooden haft' if n==0 else
                   'Ivory grille · rose enamel · plum leather'),13,'#c2b9b1')
    text(33,560,'Main view: 4×  /  inset: 1×   ·   Simulated slots, not a game screenshot',12,'#a59b95')
    page.save(out)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--previous',type=Path)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    data=json.loads((ROOT/'pixels.json').read_text())
    for n,v in data.items():
        im=image_of(v)
        check_component(im)
        im.save(a.output/(n+'.png'))
    if a.previous:
        before=json.loads(a.previous.read_text())
        board(before,data,a.output/'ORIGINS-Estudio-32-Revision.png')
    with zipfile.ZipFile(a.output/'ORIGINS-Estudio-32-Editables.zip','w',
                         compression=zipfile.ZIP_DEFLATED) as z:
        for n in data:
            z.write(a.output/(n+'.png'),'sprites/'+n+'.png')
        for n in ('pixels.json','export_pixels.py','REFERENCES.md'):
            z.write(ROOT/n,n)

if __name__ == '__main__':
    main()
