"""Original 16px flat signature art; no selectors, model alterations or resource pack."""
import argparse,json
from pathlib import Path
from hashlib import sha256
from PIL import Image
EXPECTED={'smokeglass_globe': 'e8f12b9e7415fef13e51114869cbb62760411090c18edc9204f991617a737232', 'silt_gill_censer': 'ca2e2d6cd83a8e7daf1847b5325aa99712f45c685a13c4a529a64d1223d5a128', 'brine_sifter': 'c6e9640c5803a34b6ab8a430726760c412178a0af77dc5b7f6ed6f8dca5aa225', 'surveyor_s_jaw': '09d96dc89ca24fb77f9c5a92488b4bfc80ed196dd6ac48c82f2fc0a7fbedae16'}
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
