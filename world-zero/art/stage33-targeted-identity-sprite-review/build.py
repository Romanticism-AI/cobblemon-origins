"""A selected original hand-pixel cohort from the exact combined historical artwork; no selectors."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
import json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;PACK='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30'
sha=lambda r:sha256(r).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def png(im):
 b=BytesIO();im.save(b,'PNG',compress_level=9);return b.getvalue()
def render(s):
 n=len(s['rows']);need(n in (16,32),'native dimensions');im=Image.new('RGBA',(n,n))
 for y,row in enumerate(s['rows']):
  need(len(row)==n,'native width')
  for x,c in enumerate(row):
   if c!='.':
    need(0<x<n-1 and 0<y<n-1,'transparent outer border');im.putpixel((x,y),tuple(bytes.fromhex(s['palette'][c]))+(255,))
 need(im.getchannel('A').getextrema()==(0,255),'strict alpha');return im

def build(source,out,boardfile):
 need(sha(source.read_bytes())==PACK,'exact complete historical-art review');manual=(HERE/'manual.json').read_bytes();doc=json.loads(manual);need(doc['reviewOnly'] and len(doc['studies'])==14,'exact selected scope')
 z=ZipFile(source);review=json.loads(z.read('origins-complete-visual-review.json'));by={r['identity']:r for r in review['items']};rows=[];files={};seen=set()
 for s in doc['studies']:
  r=by[s['identity']];need(s['identity'] not in seen and s['label']==r['label'],'exact selected identity');seen.add(s['identity']);oldraw=z.read(r['iconFile']);old=Image.open(BytesIO(oldraw)).convert('RGBA');need(sha(oldraw)==r['iconSHA256'] and sha(old.tobytes())==r['iconRGBA'],'unchanged original source art');new=render(s);candidate=png(new);slug=s['identity'].split(':')[1].replace('/','_');files[slug+'/old.png']=oldraw;files[slug+'/alternative.png']=candidate;rows.append((s,r,old,new))
 z.close();proof={'schema':'origins/stage33-targeted-identity-sprite-review/1','sourceCompletePackSHA256':PACK,'manualSHA256':sha(manual),'nativeClientVerified':False,'visualApproval':False,'mounted':False,'selectorsAssigned':False,'items':[{'identity':s['identity'],'label':s['label'],'reason':s['reason'],'historicalRGBA':r['iconRGBA'],'candidateRGBA':sha(new.tobytes()),'historicalNativeSize':old.width,'candidateNativeSize':new.width,'historicalSelectionUnchanged':True,'heldDecision':s['judgment'],'judgmentReason':s['judgmentReason']}for s,r,old,new in rows]}
 files['Review-Only.json']=(json.dumps(proof,indent=2)+'\n').encode()
 with ZipFile(out,'x') as zz:
  for n,v in sorted(files.items()):zz.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 board(rows,boardfile);return proof

def board(rows,path):
 W,H=1180,90+len(rows)*116;im=Image.new('RGB',(W,H),'#26343c');d=ImageDraw.Draw(im);f=lambda n,b=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
 d.text((14,11),'ORIGINS / targeted native pixel identity studies — 14 items',font=f(24,True),fill='#f6e7d4');d.text((14,46),'Original sources unchanged. Light/dark 16px slots, 64px nearest preview, binary silhouette. Alternatives not approved or mounted.',font=f(13),fill='#d3dfda')
 for i,(s,r,old,new) in enumerate(rows):
  y=82+i*116;d.rectangle((12,y,W-12,y+111),fill='#35464e',outline='#61737a');d.text((21,y+5),s['label'],font=f(16,True),fill='#f4e8d4');words=s['reason'].split();line='';yy=y+30
  for w in words:
   if d.textlength((line+' '+w).strip(),font=f(12))>300:d.text((21,yy),line,font=f(12),fill='#dce7dc');line=w;yy+=15
   else:line=(line+' '+w).strip()
  if line:d.text((21,yy),line,font=f(12),fill='#dce7dc')
  for col,source in enumerate((old,new)):
   x=350+col*410;d.text((x,y+7),'OLD' if col==0 else 'ALT',font=f(12,True),fill='#f4e8d4')
   sample=source.resize((16,16),Image.Resampling.NEAREST)
   for j,bg in enumerate(('#c4c2b5','#283037')):
    xx=x+j*36;d.rectangle((xx,y+30,xx+30,y+60),fill=bg);im.paste(sample,(xx+7,y+37),sample)
   enlarged=source.resize((64,64),Image.Resampling.NEAREST);d.rectangle((x+86,y+26,x+159,y+99),fill='#52626b');im.paste(enlarged,(x+91,y+31),enlarged)
   mono=Image.new('RGBA',sample.size,(231,220,192,255));mono.putalpha(sample.getchannel('A'));mono=mono.resize((48,48),Image.Resampling.NEAREST);d.rectangle((x+183,y+37,x+237,y+91),fill='#202c35');im.paste(mono,(x+186,y+40),mono)
  if s.get('judgment'):d.text((1000,y+7),s['judgment'],font=f(10),fill='#ffc591')
 im.save(path)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('board',type=Path);a=p.parse_args();build(a.source,a.out,a.board)
