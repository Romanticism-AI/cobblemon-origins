"""Independently authored 32px alternatives for 3 early equipment forms, unbound."""
import argparse,json
from pathlib import Path
from hashlib import sha256
from collections import deque
from PIL import Image
from export_models import require,EXPECTED,CAT
HERE=Path(__file__).resolve().parent

def export(source,catalog,out):
    require(sha256(catalog.read_bytes()).hexdigest()==CAT,'exact Stage II catalog')
    v=json.loads(source.read_text())
    require(v['schema']=='origins/early-equipment-hand32-review/1' and v['unbound'] is True,'unbound art')
    families=set();result=[]
    for r in v['studies']:
        f=r['family'];slug=r['slug']
        require(f in EXPECTED and f not in families and slug==EXPECTED[f][0].lower().replace(' ','_'),'exact early equipment name')
        rows=r['rows'];require(len(rows)==32 and all(len(x)==32 for x in rows),'exact hand32 grid')
        im=Image.new('RGBA',(32,32))
        pts=set()
        for y,line in enumerate(rows):
            for x,k in enumerate(line):
                if k=='.':continue
                im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
        remain=set(pts);sizes=[]
        while remain:
            p=remain.pop();q=[p];seen={p}
            while q:
                x,y=q.pop()
                for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if (a,b) in remain:remain.remove((a,b));seen.add((a,b));q.append((a,b))
            sizes.append(len(seen))
        require(sorted(sizes)==r['components'] and len(pts)==r['opaque'] and list(im.getbbox())==r['bbox']
                and sha256(im.tobytes()).hexdigest()==r['rgbaSHA256'],'exact hand32 raster proof')
        require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<32,'transparent margins')
        result.append((r,im));families.add(f)
    require(families==set(EXPECTED),'missing family')
    out.mkdir();items=[]
    for r,im in result:
        im.save(out/(r['slug']+'_hand32.png'))
        items.append({'family':r['family'],'name':EXPECTED[r['family']][0],'rgbaSHA256':r['rgbaSHA256'],
                      'nativeGrid':[32,32],'components':r['components'],'visualHold':True})
    (out/'Proof.json').write_text(json.dumps({'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,'native16PreviewReplaced':False,'items':items},indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();export(a.source,a.catalog,a.out)
