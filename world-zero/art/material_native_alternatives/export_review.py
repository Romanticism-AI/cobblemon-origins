"""Export manually authored unbound material alternatives."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image


def require(ok,message):
    if not ok:raise ValueError(message)


def render(row):
    m=row['manual'];expected=row['proof']['after'];rows=m['rows'];w=len(rows);require(w in (16,32) and all(len(x)==w for x in rows),'exact square manual raster')
    require((set(''.join(rows))-set('.'))<=set(m['palette']),'missing color symbol')
    image=Image.new('RGBA',(w,w));points=set()
    for y,line in enumerate(rows):
        for x,c in enumerate(line):
            if c=='.':continue
            value=bytes.fromhex(m['palette'][c]);require(len(value)==3,'exact rgb color');image.putpixel((x,y),(*value,255));points.add((x,y))
    q=deque([next(iter(points))]);seen=set(q)
    while q:
        x,y=q.popleft()
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            p=x+dx,y+dy
            if p in points and p not in seen:seen.add(p);q.append(p)
    require(seen==points and len(points)==expected['opaque'] and list(image.getbbox())==expected['bbox'] and sha256(image.tobytes()).hexdigest()==expected['sha256'],'manual shape proof changed '+m['name'])
    return image


def export(source,out):
    v=json.loads(source.read_text());require(v['schema']=='origins/material-native-alternatives/1' and v['unbound'] is True,'exact unbound review schema');out.mkdir();result=[];seen=set()
    for row in v['studies']:
        m=row['manual'];ident=row['study'];require(ident not in seen and '/' not in ident and '..' not in ident,'unique safe study');seen.add(ident)
        im=render(row);require(im.size==(16,16) and all(0<c<16 for c in im.getbbox()[:2]) and max(im.getbbox()[2:])<16,'transparent outer border');im.save(out/(ident+'.png'));result.append({'study':ident,'id':m['id'],'name':m['name'],'size':im.size,'rgbaSha256':sha256(im.tobytes()).hexdigest(),'decision':row['decision'],'mounted':False})
    (out/'Proof.json').write_text(json.dumps({'reviewOnly':True,'nativeClientVerified':False,'items':result},indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.out)
