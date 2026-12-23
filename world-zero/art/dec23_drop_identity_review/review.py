"""Eight original hand-keyed 16×16 alternatives for explicit DROP readability holds.
Exact prior 153-carrier resource archive is immutable. No pack metadata or selector writes;
the resulting texture-only overlay is OFF and requires independent visual/native client review."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
BASE='b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137'
EXPECTED={'origins:drop_f028_scentstone_nodule','origins:drop_f075_hollow_hornstone',
 'origins:drop_f089_fault_eyelet','origins:drop_f078_magma_nodule','origins:drop_f023_frost_silk',
 'origins:drop_f057_gill_pulp','origins:drop_f055_dewspun_cord','origins:drop_f060_crimson_barb'}
def h(b):return sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def raster(r):
 rows=r['rows'];palette=r['palette']
 need(len(rows)==16 and all(len(x)==16 for x in rows),'exact hand-keyed native16 grid')
 need(set(''.join(rows))<=set(palette)|{'.'} and len(palette)>=5,'exact opaque pixel palette')
 im=Image.new('RGBA',(16,16));pts={(x,y) for y,row in enumerate(rows) for x,k in enumerate(row) if k!='.'}
 for x,y in pts:im.putpixel((x,y),(*bytes.fromhex(palette[rows[y][x]]),255))
 need(len(pts)>=60 and all(1<=x<=14 and 1<=y<=14 for x,y in pts),'noncaptive margins and sufficient solid silhouette')
 seeds=set(pts);count=0
 while seeds:
  count+=1;q=[seeds.pop()]
  while q:
   x,y=q.pop()
   for n in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
    if n in seeds:seeds.remove(n);q.append(n)
 need(count==1,'single connected silhouette, no stray pixels')
 return im,len(pts)
def png(im):
 b=BytesIO();im.save(b,format='PNG',optimize=False,compress_level=9);return b.getvalue()
def zip_bytes(files):
 out=BytesIO()
 with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
  for name,data in sorted(files.items()):
   i=ZipInfo(name,(2026,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,data)
 return out.getvalue()
def silhouette(im):
 s=Image.new('RGBA',(16,16),(18,20,24,0));s.putalpha(im.getchannel('A'));return s
def board(rows):
 im=Image.new('RGB',(1080,460),'#202832');d=ImageDraw.Draw(im)
 font=ImageFont.load_default(size=13)
 d.text((8,5),'ORIGINS · Prior vs newly hand-keyed item texture · 1x / 6x / silhouette · REVIEW ONLY',font=font,fill='#f5e4bd')
 for i,(r,old,new) in enumerate(rows):
  x=10+i%4*270;y=28+i//4*212
  d.text((x,y),r['name'],font=font,fill='white')
  for j,(pic,label) in enumerate(((old,'Prior 16'),(new,'Candidate 16'))):
   px=x+j*132;d.text((px,y+21),label,font=font,fill='#dce3df')
   for k,c in enumerate(('#a2a2a2','#34383c')):
    dx=px+k*23;d.rectangle([dx,y+39,dx+17,y+56],fill=c);im.paste(pic,(dx+1,y+40),pic)
   d.rectangle([px+50,y+39,px+67,y+56],fill='#a2a2a2');s=silhouette(pic);im.paste(s,(px+51,y+40),s)
   d.rectangle([px,y+65,px+95,y+160],fill='#44494e');big=pic.resize((96,96),Image.Resampling.NEAREST);im.paste(big,(px,y+65),big)
 return im
def review(prior,source,out):
 need(h(prior.read_bytes())==BASE,'prior exact historical153 resource archive')
 manual=json.loads(source.read_text());need(manual['schema']=='origins/dec23-drop-identity-manual/1' and manual['unbound'] is True,'source review only')
 need({r['id'] for r in manual['studies']}==EXPECTED and len(manual['studies'])==len(EXPECTED),'exact held roster')
 records=[];rows=[];files={}
 with ZipFile(prior) as z:
  need(len([n for n in z.namelist() if n.startswith('assets/origins_drop/textures/item/') and n.endswith('.png')])==153,'exact prior 153 native textures')
  for r in manual['studies']:
   id=r['id'].split(':')[1];path='assets/origins_drop/textures/item/'+id+'.png';oldraw=z.read(path);old=Image.open(BytesIO(oldraw)).convert('RGBA');need(old.size==(16,16),'exact prior native16')
   model=json.loads(z.read('assets/origins_drop/models/item/'+id+'.json'))
   need('origins_drop:item/'+id in model['textures'].values(),'exact source carrier texture, no model rename')
   new,c=raster(r);need(old.tobytes()!=new.tobytes(),'original alternate raster must differ')
   files[path]=png(new);records.append(dict(id=r['id'],name=r['name'],path=path,priorRGBA=h(old.tobytes()),candidateRGBA=h(new.tobytes()),priorPNG=h(oldraw),candidatePNG=h(files[path]),opaquePixels=c,bounds=list(new.getbbox()),reason=r['reason'],visualApproved=False));rows.append((r,old,new))
 out.mkdir(parents=True,exist_ok=False);overlay=zip_bytes(files);need(zip_bytes(files)==overlay,'reproducible deterministic overlay')
 (out/'TexturePatch-OFF.zip').write_bytes(overlay)
 picture=out/'Review.png';board(rows).save(picture)
 proof=dict(schema='origins/dec23-drop-identity-review/1',priorResource=BASE,sourceSHA256=h(source.read_bytes()),texturePatchSHA256=h(overlay),boardSHA256=h(picture.read_bytes()),priorTextureCount=153,candidateTextureCount=len(files),priorTextureChanges=0,overlayContainsModels=False,overlayInstallableStandalone=False,mounted=False,nativeClientObserved=False,visualApproved=False,records=records)
 (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(review(a.prior,HERE/'manual.json',a.out),sort_keys=True))
