"""Original 16px flat reinterpretations; no selectors, model alterations or resource pack."""
import argparse,json
from pathlib import Path
from hashlib import sha256
from PIL import Image
EXPECTED={
  'reed_loom_focus': 'c651019de7aad5ab432a587133d70713dde208bb8bb666a2f643b4562516ae0f',
  'cliffhook_bracers': '0528ab6b2412f77d33a3431e603ea7984a93f3fe198da2645cf8cfeba602f72b',
}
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
    need(sha256(im.tobytes()).hexdigest()==row['rawRGBA']==EXPECTED[key],'Unexpected raw bitmap')
    need(len(cells)==row['opaquePixels'] and list(im.getbbox())==row['bbox'],'Invalid shape witness')
    seen=set();todo=[next(iter(cells))]
    while todo:
        p=todo.pop()
        if p in seen:continue
        seen.add(p);x,y=p
        todo.extend(q for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if q in cells-seen)
    need(seen==cells,'Disconnected relic silhouette')
    if key=='reed_loom_focus':
        # Actual silk warp and undyed open cuts, not colored rectangles.
        need(all((x,y) in cells for x in (5,7,9) for y in range(4,11)),'Broken silk warp')
        need(all((x,y) not in cells for x in (4,6,8,10) for y in range(4,11)),'Blocked warp separation')
    elif key=='cliffhook_bracers':
        need(all((x,y) not in cells for x,y in [(5,6),(4,7),(5,7),(6,7),(4,8),(5,8),(6,8),(5,9)]),'Blocked wrist aperture')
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
