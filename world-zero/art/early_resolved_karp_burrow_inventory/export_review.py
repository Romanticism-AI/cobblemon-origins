"""Original 16px flat signature art; no selectors, model alterations or resource pack."""
import argparse,json
from pathlib import Path
from hashlib import sha256
from PIL import Image
EXPECTED={'carpscale_chestplate': 'c7409e4fb890bd389883b235ba289e80bac9d942c0d2a75fc298ab810e471c3d', 'crown_of_the_karp': 'db947df573b19b2915eeacf5a631e91a40c0984eb4a79ab6c4a327347b3b52a8', 'burrowers_boots': '54d8a2a55e7e43ec17789a4cc9ac999f964fe492efe568361b94f646f60ffde8'}
def need(ok,message):
    if not ok:raise ValueError(message)
def raster(key,row):
    im=Image.new('RGBA',(16,16))
    need(len(row['rows'])==16,'Non-native source')
    cells=set()
    for y,chars in enumerate(row['rows']):
        need(len(chars)==16,'Clipped source row')
        for x,c in enumerate(chars):
            if c!='.':
                need(x not in (0,15) and y not in (0,15),'Transparent border required')
                rgb=bytes.fromhex(row['palette'][c]);need(len(rgb)==3,'Invalid RGB')
                im.putpixel((x,y),tuple(rgb)+(255,));cells.add((x,y))
    need(sha256(im.tobytes()).hexdigest()==row['rgbaSha256']==EXPECTED[key],'Unexpected raw bitmap')
    need(len(cells)==row['pixels'] and list(im.getbbox())==row['bbox'],'Invalid shape witness')
    rem=set(cells);parts=[]
    while rem:
        todo=[rem.pop()];n=0
        while todo:
            x,y=todo.pop();n+=1
            for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if q in rem:rem.remove(q);todo.append(q)
        parts.append(n)
    need(sorted(parts)==sorted(row['components']),'Shape connectivity changed')
    return im
def build(src):
    need(set(src)==set(EXPECTED),'Unexpected scope')
    return {key:raster(key,row) for key,row in src.items()}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('directory',type=Path)
    a=p.parse_args();art=build(json.loads(a.source.read_text()))
    a.directory.mkdir()
    for key,im in art.items():
        im.save(a.directory/(key+'_16.png'))
        im.resize((32,32),Image.Resampling.NEAREST).save(a.directory/(key+'_2x_sample.png'))
if __name__=='__main__':main()
