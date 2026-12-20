"""Hand-authored 16 and 32 pixel inventory alternatives, never selected or mounted."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from PIL import Image
import json
PIN={'F077': 'ece1499c81090a5287b167643f3742e66f05dfe194503210cafd55adffd7061d', 'F085': 'e88588de2b011b951cdf94e5ea3c90aa97e7921330d07020a5ca401ba75e92a4', 'F019': '0b6a0ca3dfe86568b09c2fd7eec55e45a387a8b1958342f20413ed2b48b524b4', 'F057': '88916ed1285689ce70a83b89c4f8a4e3a30542bbac469c6d164a8e3e7ae66043'}
def raster(row):
    n=len(row['rows']);assert n in (16,32)
    im=Image.new('RGBA',(n,n));cells=set()
    for y,chars in enumerate(row['rows']):
        assert len(chars)==n
        for x,c in enumerate(chars):
            if c=='.':continue
            assert 0<x<n-1 and 0<y<n-1
            rgb=bytes.fromhex(row['palette'][c]);assert len(rgb)==3
            im.putpixel((x,y),tuple(rgb)+(255,));cells.add((x,y))
    p=row['after'];digest=sha256(im.tobytes()).hexdigest()
    assert digest==p['sha256']==PIN[row['id']] and list(im.getbbox())==p['bbox'] and len(cells)==p['opaque']
    parts=0
    while cells:
        parts+=1;q=[cells.pop()]
        while q:
            x,y=q.pop()
            for e in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if e in cells:cells.remove(e);q.append(e)
    assert parts==p['components']
    return im
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();d=json.loads(a.source.read_text());a.out.mkdir()
    assert {v['id'] for v in d['variants']}=={'F077','F085','F019','F057'}
    for v in d['variants']:
        im=raster(v);im.save(a.out/(v['id']+'_'+str(im.width)+'px.png'))
        assert v['preferred']==(v['id']!='F057')
