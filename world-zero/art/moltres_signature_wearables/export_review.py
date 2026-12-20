"""Original 16px flat signature art; no selectors, model alterations or resource pack."""
import argparse,json
from pathlib import Path
from hashlib import sha256
from PIL import Image
EXPECTED={
  'duneglass_goggles': '04bb2102af9472619fbd0a7a63bac57c7b352536e01bc626435bf63ea1684695',
  'spinefold_cuirass': '6e5ddb325204d9aa74218350c204097d733b1900a023979f249cab7da42948bc',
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
    if key=='duneglass_goggles':
        need(im.getbbox()[3]-im.getbbox()[1]==6,'Low profile lost')
        need(row['rows'][8][8]=='w' and row['rows'][10][8]=='.','Bridge or lens gap lost')
    elif key=='spinefold_cuirass':
        need(all(row['rows'][y][12]=='Z' for y in (6,9)),'Missing lateral hinge pin')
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
