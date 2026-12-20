"""Single hand-authored closed boots inventory preview."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from PIL import Image
import json
def build(source,out):
    d=json.loads(source.read_text());assert d['id']=='F084' and d['slot']=='Feet'
    image=Image.new('RGBA',(16,16));assert len(d['rows'])==16
    for y,row in enumerate(d['rows']):
        assert len(row)==16
        for x,c in enumerate(row):
            if c!='.':
                assert 0<x<15 and 0<y<15
                image.putpixel((x,y),tuple(bytes.fromhex(d['palette'][c]))+(255,))
    assert sha256(image.tobytes()).hexdigest()==d['rgbaSha256'] and list(image.getbbox())==d['bbox']
    cells={(x,y) for x in range(16) for y in range(16) if image.getpixel((x,y))[3]}
    assert len(cells)==d['pixels'];parts=[]
    while cells:
        queue=[cells.pop()];n=0
        while queue:
            x,y=queue.pop();n+=1
            for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if p in cells:cells.remove(p);queue.append(p)
        parts.append(n)
    assert sorted(parts)==sorted(d['components']);n=sum(parts)
    out.mkdir()
    with (out/'kindle_greaves.png').open('xb') as f:image.save(f,'PNG')
    (out/'Proof.json').write_text(json.dumps({'rawRGBA':d['rgbaSha256'],'pixels':n,'mounted':False,'nativeClient':False,'gameIssued':False},sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();build(a.source,a.out)
