"""Three better-differentiated detail trials from explicit held material art; no blanket replacement."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'signed_drop_held_variants'))
from review_variants import review,ASSOCIATIONS
sys.path.insert(0,str(ART/'canonical_inventory_alternatives'))
from export_review import render,require
EXPECTED={'Dewspun Cord','Scentglass Lens','Conductive Tuft'}
def digest(im):return sha256(im.tobytes()).hexdigest()
def large(r):
 require(r['size']==32 and len(r['rows'])==32 and all(len(x)==32 for x in r['rows']),'native hand32 grid')
 im=Image.new('RGBA',(32,32));pts=set()
 for y,line in enumerate(r['rows']):
    for x,k in enumerate(line):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
 remaining=set(pts);counts=[]
 while remaining:
    q=[remaining.pop()];c=set(q)
    while q:
        x,y=q.pop()
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if (a,b) in remaining:remaining.remove((a,b));q.append((a,b));c.add((a,b))
    counts.append(len(c))
 p=r['proof'];require(len(counts)==1 and sorted(counts)==p['components'] and len(pts)==p['opaque'] and list(im.getbbox())==p['bounds'] and digest(im)==p['rgbaSHA256'],'manual hand32 raster integrity')
 require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<32,'margin')
 return im
def export(source,catalog,out):
    base=ART/'signed_drop_held_variants/manual.json';rows,proof=review(base,catalog)
    alt={r['name']:(im,r) for _,im,r in rows}
    old={}
    for folder in ('signed_drop_native16_candidates','material_native_alternatives'):
        for row in json.loads((ART/folder/'manual.json').read_text())['studies']:
            name=row['manual']['name']
            if name in EXPECTED:old[name]=render(row)
    v=json.loads(source.read_text());require(v['schema']=='origins/signed-drop-held-32-detail/1' and v['unbound'] is True and v['catalogSHA256']==proof['catalogSHA256'],'exact signed detail draft')
    data={};records=[]
    for r in v['studies']:
        f,name=r['family'],r['name']
        require(name in EXPECTED and name not in data and f==ASSOCIATIONS[name][0],'exact held canonical material')
        im=large(r);data[name]=im
        require(digest(old[name])==alt[name][1]['priorRGBA'],'original raw proof changed')
        records.append({'family':f,'name':name,'nativeGrid':[32,32],'prior16RGBA':digest(old[name]),'heldAlt16RGBA':digest(alt[name][0]),'detail32RGBA':digest(im),'reason':r['reason'],'visualHold':True,'mountAuthorized':False})
    require(set(data)==EXPECTED,'exact targeted held group')
    out.mkdir()
    for name,im in data.items():im.save(out/(name.lower().replace(' ','_')+'_32.png'))
    s=Image.new('RGB',(930,380),'#28343c');d=ImageDraw.Draw(s);font=ImageFont.load_default(size=12)
    d.text((8,6),'ORIGINS · Three held material detail trials, native16 vs independent hand32',font=font,fill='#f0dfbb')
    for i,(name,im) in enumerate(data.items()):
        x=i%3*310;y=27+i//3*173;d.text((x+4,y+3),name,font=font,fill='white')
        choices=((old[name],'prior16'),(alt[name][0],'held alt16'),(im,'32→16'),(im,'native32'))
        for j,(pic,label) in enumerate(choices):
            px=x+5+j*76;d.text((px,y+23),label,fill='#dbe6de')
            n=pic if j==3 else pic.resize((16,16),Image.Resampling.NEAREST)
            s.paste(n,(px,y+45),n);big=pic.resize((64,64),Image.Resampling.NEAREST);s.paste(big,(px+4,y+82),big)
    s.save(out/'Review.png')
    p={'reviewOnly':True,'prior16PreviewReplaced':False,'nativeClientObserved':False,
       'stockFreeBoardSHA256':sha256((out/'Review.png').read_bytes()).hexdigest(),
       'rejectedWithoutNewSource':v['rejectedWithoutNewSource'],'items':records}
    (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for n in ('source','catalog','out'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.source,a.catalog,a.out)
