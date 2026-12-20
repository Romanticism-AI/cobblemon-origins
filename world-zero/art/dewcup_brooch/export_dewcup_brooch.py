"""Original hand keyed F035 inventory sprite, unbound, exact native 16px."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image
import json
def build(source):
    j=json.loads(source.read_bytes());n=j['size'];assert n==16 and len(j['rows'])==n
    im=Image.new('RGBA',(n,n))
    for y,row in enumerate(j['rows']):
        assert len(row)==n
        for x,c in enumerate(row):
            if c!='.':im.putpixel((x,y),tuple(bytes.fromhex(j['palette'][c]))+(255,))
    assert sha256(im.tobytes()).hexdigest()==j['review']['rgbaSha256']
    assert list(im.getbbox())==j['review']['bbox']
    wanted={(x,y) for x in range(n) for y in range(n) if im.getpixel((x,y))[3]}
    assert len(wanted)==94
    queue=[wanted.pop()]
    while queue:
        x,y=queue.pop()
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in wanted:wanted.remove(p);queue.append(p)
    assert not wanted
    return im
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    with a.out.open('xb') as f:build(a.source).save(f,format='PNG')
