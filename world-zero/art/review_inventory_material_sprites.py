"""Produce a matched 32/16 comparison from the exact declared lower art stack."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFont
from inventory_material_sprites import MATERIALS, sprite, verify_underlays


def review(underlays, output, *, tools=False):
    if tools:
        from starter_tool_sprites import IDS, ToolRoute, art16, art32
        entries={k:ToolRoute(*v) for k,v in IDS.items()}
        render=lambda k,size=32: art16(k) if size==16 else art32(k)
        title='ORIGINS  /  STARTER TOOL ICONS'
        detail='Exact previous inventory artwork; 3D held item models unchanged.'
        captions=('Articuno / axe','Zapdos / shears','Moltres / pick')
    else:
        entries=MATERIALS
        render=sprite
        title='ORIGINS  /  HARVEST MATERIALS'
        detail='Exact previous artwork and redrawn sprites, not in-client captures.'
        captions=('Articuno / wood','Zapdos / fiber','Moltres / ore')
    verify_underlays(underlays,entries)
    previous={}
    for path in underlays:
        with ZipFile(path) as pack:
            names=set(pack.namelist())
            for key,item in entries.items():
                uv=f'assets/{item.namespace}/textures/item/{key}.png'
                if uv in names:
                    previous[key]=Image.open(BytesIO(pack.read(uv))).convert('RGBA')
    if not all(key in previous and previous[key].size==(32,32) for key in entries):
        raise ValueError("Comparison requires the actual previous inventory bitmaps")
    canvas=Image.new('RGB',(1024,620),'#101923')
    drawer=ImageDraw.Draw(canvas)
    def font(n):
        return ImageFont.truetype('DejaVuSans.ttf',n)
    def tile(src,x,y,size,background):
        drawer.rounded_rectangle((x,y,x+147,y+133),radius=8,fill=background)
        shown=src.resize((size,size),Image.Resampling.NEAREST)
        canvas.paste(shown,(x+(147-size)//2,y+(133-size)//2),shown)
    drawer.text((30,22),title,font=font(28),fill='#e7eee6')
    drawer.text((31,65),detail,font=font(16),fill='#a9b7c4')
    for x,label in [(273,'Old 32 px'),(458,'New 32 px'),(643,'New 16 px'),(828,'New: actual size')]:
        drawer.text((x,104),label,font=font(14),fill='#bac7d2')
    for i,(key,item) in enumerate(entries.items()):
        y=130+i*156
        drawer.text((31,y+40),item.name,font=font(18),fill='#f5ead4')
        drawer.text((31,y+68),captions[i],font=font(13),fill='#91a6b8')
        tile(previous[key],273,y,96,'#24313d')
        tile(render(key),458,y,96,'#24313d')
        tile(render(key,16),643,y,96,'#33414e')
        tile(render(key,16),828,y,16,'#d4d3cb')
        drawer.line((30,y+141,989,y+141),fill='#334555')
    with output.open('xb') as f:
        canvas.save(f,format='PNG')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--underlay',type=Path,action='append',required=True)
    p.add_argument("--tools",action="store_true")
    a=p.parse_args()
    review(a.underlay,a.output,tools=a.tools)
