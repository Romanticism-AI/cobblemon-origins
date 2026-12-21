"""Actual-pixel comparison of two exact Hunter shortbow source sprites."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256,sha1
from io import BytesIO
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont
import json,sys,importlib.util
from export_review import ROWS,CAT,ART,require,digest
sys.path.insert(0,str(ART))
from inspect_inventory_silhouette_overlap import near_overlap
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
def rgba(im):return sha256(im.tobytes()).hexdigest()
def raster(r):
 n=r['size'];require(n==32 and len(r['rows'])==n and all(len(s)==n for s in r['rows']),'hand32 only')
 im=Image.new('RGBA',(n,n));pts=set()
 for y,row in enumerate(r['rows']):
  for x,k in enumerate(row):
   if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
 p=r['proof'];require(list(im.getbbox())==p['bounds'] and len(pts)==p['opaque'] and rgba(im)==p['rgbaSHA256'],'exact manual pixels')
 require(min(im.getbbox()[:2])>=2 and max(im.getbbox()[2:])<=30,'clear margin')
 seen=set();q=[next(iter(pts))]
 while q:
  x,y=q.pop()
  if (x,y) in seen:continue
  seen.add((x,y));q.extend((a,b) for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if (a,b) in pts and (a,b) not in seen)
 require(seen==pts and p['components']==[len(pts)],'one continuous bow and cord')
 return im
def mask(im):
 im=im.resize((16,16),Image.Resampling.NEAREST)
 return {(x,y) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]>0}
def review(source,catalog):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact signed catalog')
 doc=json.loads(raw);gear={r['id']:r['equipment'][0] for r in doc['batch']}
 v=json.loads(source.read_text());require(v['schema']=='origins/hunter-shortbow-inventory32/1' and v['unbound'] is True,'unbound')
 old={};new={};rows=[]
 for r in v['studies']:
  f=r['family'];row=ROWS[f];require(f not in new and gear[f]['item']==row['name']==r['name'],'exact signature label')
  src=ART/row['folder'];require({k:digest(src/k) for k in row['pins']}==row['pins'],'exact original shape')
  spec=importlib.util.spec_from_file_location(row['folder'],src/'export_review.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  old[f]=m.raster(json.loads((src/'manual_source.json').read_text()));new[f]=raster(r)
  rows.append({'family':f,'name':r['name'],'priorNative16RGBA':rgba(old[f]),'newHand32RGBA':rgba(new[f]),'newNearest16RGBA':rgba(new[f].resize((16,16),Image.Resampling.NEAREST)),
      'priorBounds':list(old[f].getbbox()),'newNearest16Bounds':list(new[f].resize((16,16),Image.Resampling.NEAREST).getbbox()),'reason':r['reason'],'visualHold':True})
 require(set(new)==set(ROWS),'both exact items')
 before,_=near_overlap(mask(old['F053']),mask(old['F059']));after,_=near_overlap(mask(new['F053']),mask(new['F059']))
 require(after<before,'same-grid silhouettes not meaningfully distinct')
 return old,new,{'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,'priorPreviewReplaced':False,'bowAlphaJaccard':{'prior16':round(before,4),'newNearest16':round(after,4),'metricNotApproval':True},'items':rows}
def export(source,catalog,out,stock=None):
 old,new,p=review(source,catalog);out.mkdir()
 for f,im in new.items():im.save(out/(f+'_hand32.png'))
 def plate(stockim=None):
  w=760 if stockim else 570;s=Image.new('RGB',(w,480),'#28353e');d=ImageDraw.Draw(s);font=ImageFont.load_default(size=13)
  d.text((7,5),'ORIGINS | Shortbow inventory review | actual 1x + zoom',font=font,fill='#eadab3')
  for i,(f,row) in enumerate(ROWS.items()):
   y=25+i*225;d.text((7,y),row['name'],fill='white',font=font)
   choices=[('Original native16',old[f]),('New hand32',new[f]),('New nearest16',new[f].resize((16,16),Image.Resampling.NEAREST))]
   if stockim:choices.append(('Stock bow',stockim))
   for j,(label,im) in enumerate(choices):
    x=j*190;d.text((x+5,y+21),label,fill='white',font=font)
    for k,bg in enumerate(('#b9bdb4','#262b2d')):
     yy=y+43+k*85;d.rectangle((x+3,yy,x+185,yy+80),fill=bg)
     s.paste(im,(x+8,yy+13),im);big=im.resize((64,64),Image.Resampling.NEAREST);s.paste(big,(x+69,yy+7),big)
     d.text((x+8,yy+50),'1x / '+('2x' if im.width==32 else '4x'),font=font,fill='#262b2d' if k==0 else '#eee')
  return s
 plate().save(out/'Review.png');p['stockFreeReviewSHA256']=digest(out/'Review.png')
 if stock:
  require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact signed stock jar')
  with ZipFile(stock) as z:im=Image.open(BytesIO(z.read('assets/minecraft/textures/item/bow.png'))).convert('RGBA')
  plate(im).save(out/'Private-Stock-Comparison.png');p['privateStockReviewSHA256']=digest(out/'Private-Stock-Comparison.png')
 (out/'IconProof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);p.add_argument('--stock',type=Path);a=p.parse_args();export(a.source,a.catalog,a.out,a.stock)
