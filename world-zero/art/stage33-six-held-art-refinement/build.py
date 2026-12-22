"""Six originally retained visual holds, independently hand-keyed 32px V4 studies."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
from PIL import Image,ImageDraw,ImageFont
import json
HERE=Path(__file__).resolve().parent;PACK='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30';PREV='dde8f873cdbf175ba7feabd3a3bf966d039058ffad7b7f7f0cf8ab638d2b1a0f'
sha=lambda r:sha256(r).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def png(im):
 b=BytesIO();im.save(b,'PNG',compress_level=9);return b.getvalue()
def render(s):
 im=Image.new('RGBA',(32,32));need(len(s['rows'])==32,'native32 source');
 for y,row in enumerate(s['rows']):
  need(len(row)==32,'native32 width')
  for x,c in enumerate(row):
   if c!='.':need(0<x<31 and 0<y<31,'transparent outer margin');im.putpixel((x,y),tuple(bytes.fromhex(s['palette'][c]))+(255,))
 need(im.getchannel('A').getextrema()==(0,255),'binary transparency');return im

def board(rows,path):
 W,H=1470,90+6*160;im=Image.new('RGB',(W,H),'#26343c');d=ImageDraw.Draw(im);f=lambda n,b=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
 d.text((14,12),'ORIGINS / six held identities • native32 refinement',font=f(25,True),fill='#f5e8d7');d.text((14,45),'Old selected vs prior retained alternate vs new hand-keyed 32px • exact 16px light/dark slot samples and 96px nearest pixels',font=f(14),fill='#d3e0d9')
 for i,(r,old,prev,new) in enumerate(rows):
  y=82+i*160;d.rectangle((10,y,W-12,y+150),fill='#37484f',outline='#62737c');d.text((18,y+6),r['label'],font=f(16,True),fill='#f5e7d0');line='';yy=y+31
  for w in r['reason'].split():
   if d.textlength((line+' '+w).strip(),font=f(12))>300:d.text((18,yy),line,font=f(12),fill='#d6e1d8');line=w;yy+=15
   else:line=(line+' '+w).strip()
  if line:d.text((18,yy),line,font=f(12),fill='#d6e1d8')
  if r.get('judgment'):d.text((18,y+125),r['judgment'],font=f(11,True),fill='#ffcc95')
  for j,(label,src) in enumerate((('OLD',old),('PREVIOUS ALT',prev),('NEW 32',new))):
   x=335+j*370;d.text((x,y+5),label,font=f(12,True),fill='#eee4d2');sample=src.resize((16,16),Image.Resampling.NEAREST)
   for k,bg in enumerate(('#c4c1b4','#293037')):
    xx=x+k*36;d.rectangle((xx,y+30,xx+30,y+60),fill=bg);im.paste(sample,(xx+7,y+37),sample)
   big=src.resize((96,96),Image.Resampling.NEAREST);d.rectangle((x+78,y+27,x+185,y+137),fill='#52636d');im.paste(big,(x+84,y+34),big);mono=Image.new('RGBA',sample.size,(231,220,192,255));mono.putalpha(sample.getchannel('A'));mono=mono.resize((48,48),Image.Resampling.NEAREST);d.rectangle((x+210,y+53,x+265,y+110),fill='#202c35');im.paste(mono,(x+214,y+57),mono)
 im.save(path)
def build(source,previous,out,board_path):
 need(sha(source.read_bytes())==PACK and sha(previous.read_bytes())==PREV,'exact historical and prior alternative sources');raw=(HERE/'manual.json').read_bytes();j=json.loads(raw);need(j['reviewOnly'] and len(j['studies'])==6,'exact scope');rows=[];files={};proof=[]
 with ZipFile(source) as z,ZipFile(previous) as p:
  by={r['identity']:r for r in json.loads(z.read('origins-complete-visual-review.json'))['items']};prev={r['identity']:r for r in json.loads(p.read('Review-Only.json'))['items']}
  for s in j['studies']:
   id=s['identity'];r=by[id];pr=prev[id];need(r['label']==s['label']==pr['label'] and 'KEEP OLD' in pr['heldDecision'],'only exact previously retained identity');slug=id.split(':')[1].replace('/','_');oldraw=z.read(r['iconFile']);prevraw=p.read(slug+'/alternative.png');old=Image.open(BytesIO(oldraw)).convert('RGBA');previousIm=Image.open(BytesIO(prevraw)).convert('RGBA');need(sha(oldraw)==r['iconSHA256'] and sha(old.tobytes())==r['iconRGBA']==pr['historicalRGBA'] and sha(previousIm.tobytes())==pr['candidateRGBA'],'exact preserved prior images');new=render(s);files[slug+'/old.png']=oldraw;files[slug+'/prior_alternative.png']=prevraw;files[slug+'/new32.png']=png(new);rows.append((s,old,previousIm,new));proof.append({'identity':id,'label':s['label'],'oldRGBA':r['iconRGBA'],'priorAlternativeRGBA':pr['candidateRGBA'],'new32RGBA':sha(new.tobytes()),'reason':s['reason'],'judgment':s['judgment'],'judgmentReason':s['judgmentReason'],'historicalSelectionUnchanged':True})
 report={'schema':'origins/stage33-six-held-sprite-refinement/1','sourcePackSHA256':PACK,'priorReviewSHA256':PREV,'manualSHA256':sha(raw),'mounted':False,'visualApproval':False,'nativeClientVerified':False,'selectorsAssigned':False,'items':proof};files['Review-Only.json']=(json.dumps(report,indent=2)+'\n').encode()
 with ZipFile(out,'x')as z:
  for n,v in sorted(files.items()):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 board(rows,board_path);return report
if __name__=='__main__':
 p=ArgumentParser();
 for k in ('source','previous','out','board'):p.add_argument(k,type=Path)
 a=p.parse_args();build(a.source,a.previous,a.out,a.board)
