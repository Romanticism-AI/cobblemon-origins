"""Original hand-keyed Cistern Fitting clamp study. Not an installable pack."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image, ImageDraw
from io import BytesIO
import json
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import cistern_fitting

def icon():
    spec=json.loads((ROOT/'pixels.json').read_text())
    assert spec['resolution']==32 and len(spec['rows'])==32
    im=Image.new('RGBA',(32,32))
    for y,(start,row) in enumerate(spec['rows']):
        assert start>=0 and start+len(row)<=32
        for x,p in enumerate(row,start):
            if p!='.':
                im.putpixel((x,y),(*spec['palette'][p],255))
    assert sha256(im.tobytes()).hexdigest()==spec['rgba_sha256']
    return im

def silhouette(im):
    opaque={(x,y) for y in range(32) for x in range(32) if im.getpixel((x,y))[3]}
    todo=[next(iter(opaque))]; seen=set()
    while todo:
        x,y=todo.pop()
        if (x,y) in seen or (x,y) not in opaque:continue
        seen.add((x,y));todo.extend(((x+1,y),(x-1,y),(x,y+1),(x,y-1)))
    if seen!=opaque or any(min(x,y,31-x,31-y)<1 for x,y in opaque):
        raise ValueError('Icon disconnected or clips border')
    return len(opaque)

def board(new, old):
    # Display-sized light/dark slots; intentionally not a screenshot.
    image=Image.new('RGB',(320,150),'#252b33')
    draw=ImageDraw.Draw(image)
    draw.text((8,5),'Cistern Fitting | comparison, not client',fill='white')
    for offset,size in ((0,16),(72,32)):
        for i,im in enumerate((old,new)):
            for k,bg in enumerate(('#c6c6c6','#353538')):
                x=10+i*156+k*65;y=27+offset
                patch=im.resize((size,size),Image.Resampling.NEAREST)
                image.paste(bg,(x-2,y-2,x+size+2,y+size+2))
                image.paste(patch,(x,y),patch)
            draw.text((10+i*156,48+offset+max(0,size-16)),('old' if i==0 else 'new')+f' {size}px',fill='white')
    return image

def export(out):
    new=icon(); count=silhouette(new)
    old=Image.open(BytesIO(cistern_fitting.sprite())).convert('RGBA')
    out.mkdir(exist_ok=False,parents=True)
    new.save(out/'Cistern-Fitting-Review.png')
    board(new,old).save(out/'Cistern-Fitting-Comparison.png')
    (out/'review.json').write_text(json.dumps({'mode':'review_only','rgbaSha256':sha256(new.tobytes()).hexdigest(),'opaqueTexels':count,'modelChanged':False,'clientTested':False,'selectorChanged':False},indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);export(p.parse_args().out)
