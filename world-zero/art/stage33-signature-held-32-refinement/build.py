"""Two independent original held signature pixel studies, no historical alias or selector binding."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
from PIL import Image,ImageDraw,ImageFont
import json
HERE=Path(__file__).resolve().parent;ART=HERE.parent;CHOICES='67173f6b916e718f167a89cae710507053d60e41124f5275122df3cfe62d1023';ALT='f868b2e268007ceceed6efd8304fb1dcdcf5d49f02384ef03f83bcc02ff86e34';OLD='ef67db2af1796ffae1f6d9b18d1d05b9bffcdf2f1b947efb909132f21d62f389'
sha=lambda r:sha256(r).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def png(im):
 b=BytesIO();im.save(b,'PNG',compress_level=9);return b.getvalue()
def draw(rows,pal):
 n=len(rows);need(n in (16,32),'native raster size');im=Image.new('RGBA',(n,n))
 for y,row in enumerate(rows):
  need(len(row)==n,'native row width')
  for x,c in enumerate(row):
   if c!='.':need(0<x<n-1 and 0<y<n-1,'transparent frame');im.putpixel((x,y),tuple(bytes.fromhex(pal[c]))+(255,))
 need(im.getchannel('A').getextrema()==(0,255),'native alpha');return im

def build(sources,out,boardfile):
 c=(ART/'stage33_signature_pack_review/choices.json').read_bytes();a=(ART/'canonical_inventory_alternatives/manual.json').read_bytes();o=(ART/'native32-inventory/pixels.json').read_bytes();need([sha(x)for x in (c,a,o)]==[CHOICES,ALT,OLD],'exact historical unbound references');choices={r['identity']:r for r in json.loads(c)['items']};manual=(HERE/'manual.json').read_bytes();j=json.loads(manual);need(j['reviewOnly'] and len(j['studies'])==2,'exact held scope');rows=[];files={};proof=[]
 for s in j['studies']:
  id=s['identity'];r=choices[id];need(r['mode']=='hold' and r['label']==s['label'],'held historical exact label');refs=[];slug=id.split('/')[1]
  if slug=='windward_mantle':
   raw=(sources/r['reference']/'icon.png').read_bytes();old=Image.open(BytesIO(raw)).convert('RGBA');need(sha(old.tobytes())==r['referenceRGBA'],'exact old 16');refs.append(('old native16 hold',old));v=next(v for v in json.loads(a)['studies'] if v['manual']['name']==s['label']);alt=draw(v['manual']['rows'],v['manual']['palette']);need(sha(alt.tobytes())==v['proof']['after']['sha256'],'exact old unbound32');refs.append(('older 32 split cloth',alt))
  else:
   v=json.loads(o)['rift_ring'];need(v['title']==s['label'],'exact archival label art reference only');old=draw(v['grid'],v['palette']);refs.append(('archival art only; no alias mapping',old))
  new=draw(s['rows'],s['palette']);refs.append(('new independent native32',new));rows.append((s,refs));
  for i,(_,im) in enumerate(refs):files[slug+'/'+str(i)+'.png']=png(im)
  proof.append({'identity':id,'label':s['label'],'oldMode':'hold','judgment':s.get('judgment','review only'),'reason':s['reason'],'historicalReferenceHashes':[sha(im.tobytes())for _,im in refs[:-1]],'newRGBA':sha(new.tobytes()),'historicalSelectionUnchanged':True,'historicalAliasBound':False})
 obj={'schema':'origins/stage33-signature-held-32-refinement/1','choicesSHA256':CHOICES,'manualSHA256':sha(manual),'mounted':False,'visualApproval':False,'nativeClientVerified':False,'selectorsAssigned':False,'items':proof};files['Review-Only.json']=(json.dumps(obj,indent=2)+'\n').encode()
 with ZipFile(out,'x')as z:
  for n,v in sorted(files.items()):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 board(rows,boardfile);return obj

def board(rows,p):
 im=Image.new('RGB',(1180,600),'#28373e');d=ImageDraw.Draw(im);f=lambda n,b=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n);d.text((12,10),'ORIGINS / two held signature native32 alternatives',font=f(25,True),fill='#f3e6d4');d.text((12,45),'Exact held art references only. No historical alias, current selector, title or slot approval; 16px slot + 96px enlargement.',font=f(13),fill='#d8e1da')
 for row,(s,refs) in enumerate(rows):
  y=77+row*252;d.rectangle((10,y,1168,y+240),fill='#394951',outline='#62747a');d.text((20,y+8),s['label'],font=f(18,True),fill='#f6e7d5');line='';yy=y+38
  for word in s['reason'].split():
   if d.textlength((line+' '+word).strip(),font=f(12))>260:d.text((20,yy),line,font=f(12),fill='#d8e6dd');line=word;yy+=16
   else:line=(line+' '+word).strip()
  if line:d.text((20,yy),line,font=f(12),fill='#d8e6dd')
  if s.get('judgment'):d.text((20,y+205),s['judgment'],font=f(11,True),fill='#ffc797')
  for i,(label,src) in enumerate(refs):
   x=300+i*285;d.text((x,y+8),label,font=f(11,True),fill='#f3e6d4');sample=src.resize((16,16),Image.Resampling.NEAREST)
   for k,bg in enumerate(('#c5c2b3','#26323a')):
    xx=x+k*36;d.rectangle((xx,y+35,xx+30,y+65),fill=bg);im.paste(sample,(xx+7,y+42),sample)
   big=src.resize((96,96),Image.Resampling.NEAREST);d.rectangle((x+82,y+35,x+190,y+144),fill='#53656e');im.paste(big,(x+88,y+41),big)
   mono=Image.new('RGBA',(16,16),(233,223,194,255));mono.putalpha(sample.getchannel('A'));mono=mono.resize((48,48),Image.Resampling.NEAREST);d.rectangle((x+105,y+164,x+167,y+226),fill='#202d35');im.paste(mono,(x+112,y+171),mono)
 im.save(p)
if __name__=='__main__':
 p=ArgumentParser();
 for k in ('sources','out','board'):p.add_argument(k,type=Path)
 a=p.parse_args();build(a.sources,a.out,a.board)
