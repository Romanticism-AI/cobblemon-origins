"""Original native 16px F001/F004 skill glyph studies, unbound."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image
import json
def images(source):
    s=json.loads(source.read_text());out={}
    assert set(s['items'])=={'sturdy','keen_eye','quick_attack'}
    for key,j in s['items'].items():
        im=Image.new('RGBA',(16,16));assert len(j['rows'])==16
        for y,row in enumerate(j['rows']):
            assert len(row)==16
            for x,c in enumerate(row):
                if c!='.':im.putpixel((x,y),tuple(bytes.fromhex(j['palette'][c]))+(255,))
        assert list(im.getbbox())==j['bbox'] and sha256(im.tobytes()).hexdigest()==j['rgbaSha256']
        rem={(x,y) for x in range(16) for y in range(16) if im.getpixel((x,y))[3]}
        assert len(rem)==j['pixels'] and all(0<x<15 and 0<y<15 for x,y in rem)
        parts=[]
        while rem:
            queue=[rem.pop()];n=0
            while queue:
                x,y=queue.pop();n+=1
                for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if q in rem:rem.remove(q);queue.append(q)
            parts.append(n)
        assert sorted(parts,reverse=True)==sorted(j['components'],reverse=True)
        out[key]=im
    return out
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();a.out.mkdir()
    for key,im in images(a.source).items():
        with (a.out/(key+'.png')).open('xb') as f:im.save(f,'PNG')
    print('Three native 16px hand-keyed original glyphs: exact alpha, components and raw hashes PASS')
