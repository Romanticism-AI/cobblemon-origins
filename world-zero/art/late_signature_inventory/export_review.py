"""Hand-keyed flat Stage II gear visuals, never assigned native slots."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image
import json
def build(source,out):
    j=json.loads(source.read_text());assert len(j['items'])==6
    out.mkdir()
    proof={}
    for key,v in j['items'].items():
        p=v.get('proof',v);digest=p.get('rgbaSha256',p.get('rawRGBA'));count=p.get('pixels',p.get('opaquePixels'))
        im=Image.new('RGBA',(16,16));assert len(v['rows'])==16
        for y,row in enumerate(v['rows']):
            assert len(row)==16
            for x,c in enumerate(row):
                if c!='.':im.putpixel((x,y),tuple(bytes.fromhex(v['palette'][c]))+(255,))
        assert sha256(im.tobytes()).hexdigest()==digest and list(im.getbbox())==p['bbox']
        rem={(x,y) for x in range(16) for y in range(16) if im.getpixel((x,y))[3]};assert len(rem)==count
        parts=[]
        while rem:
            q=[rem.pop()];n=0
            while q:
                x,y=q.pop();n+=1
                for xy in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if xy in rem:rem.remove(xy);q.append(xy)
            parts.append(n)
        assert sorted(parts)==sorted(p.get('components',parts)) and len(parts)==p.get('componentCount',len(parts))
        assert all(0<x<15 and 0<y<15 for y in range(16) for x in range(16) if im.getpixel((x,y))[3])
        with (out/(key+'.png')).open('xb') as f:im.save(f,'PNG')
        proof[key]={'family':v['id'],'name':v['name'],'rawRGBA':digest,'components':parts}
    (out/'Proof.json').write_text(json.dumps({'items':proof,'mounted':False,'nativeClient':False,'equipmentAssigned':False},indent=2,sort_keys=True)+'\n')
    return proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    print(json.dumps(build(a.source,a.out),indent=2))
