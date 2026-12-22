"""Four remaining canonical stage33 held botanical/chitin/wick visual studies. No archive overwrite or selector."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[1]
PRIOR= WORLD/'art/signed_drop_native16_candidates/manual.json'
EVIDENCE=WORLD/'qa/evidence/Stage33-All153-Drop-Art-Review-Offline.json'
PINS={'previousManualSHA256':'3e1faae0cf153c66a0bbd4fc362e68d673b3dba7669708b078915307f84b8480',
      'stage33ArtReportSHA256':'52ccd291e0279a7ebc75957aa5a4f9378f3a69168bbfc4b6de10feee7501fd8e'}
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
EXPECTED={
 'Canopy Barb':('origins:drop_f053_canopy_barb','F053','common_specific',641212),
 'Chitin Shaving':('origins:drop_f054_chitin_shaving','F054','common_specific',641216),
 'Shear Serration':('origins:drop_f054_shear_serration','F054','rare_signature',641218),
 'Counterglow Wick':('origins:drop_f086_counterglow_wick','F086','rare_signature',641346)}
DECISIONS={
 'Canopy Barb':'New woody backward hook more clearly bent than prior twig; exact botanical material remains ambiguous.',
 'Chitin Shaving':'Broad open peeled ribbon distinguishes from a living leaf, but can be mistaken for curled metal or ring fragment.',
 'Shear Serration':'Pale stepped cutting edge and dark chitin mass contrast more clearly than old blade-shaped leaf.',
 'Counterglow Wick':'Retain prior brighter cap for first-read warmth; alternate upright char stub and split braid clarify form but dark slot can lose detail. Canopy Barb shape overlap remains worse.'}
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def png(im):
 o=BytesIO();im.save(o,format='PNG',compress_level=9);return o.getvalue()
def old_rasters():
 need(digest(PRIOR.read_bytes())==PINS['previousManualSHA256'] and digest(EVIDENCE.read_bytes())==PINS['stage33ArtReportSHA256'],'exact prior manual/manifest pins')
 reports={s['label']:s for s in json.loads(EVIDENCE.read_text())['items'] if s['label'] in EXPECTED}
 need(set(reports)==set(EXPECTED) and all(r['qualityHold'] and r['visualApproval'] is False for r in reports.values()),'exact held prior scope')
 out={}
 for row in json.loads(PRIOR.read_text())['studies']:
  m=row['manual'];n=m['name']
  if n not in EXPECTED:continue
  id_,family,cat,code=EXPECTED[n];r=reports[n]
  need((m['family'],m['category'],r['identity'],r['modelId'],r['fallback'])==(family,cat,id_,code,code+1),'changed prior identity')
  im=Image.new('RGBA',(16,16))
  for y,run in enumerate(m['rows']):
   need(len(run)==16,'old raster width')
   for x,c in enumerate(run):
    if c!='.':im.putpixel((x,y),tuple(bytes.fromhex(m['palette'][c]))+(255,))
  need(digest(im.tobytes())==r['rgbaSha256'],'old exact RGBA proof differs')
  out[n]=(im,r)
 need(set(out)==set(EXPECTED),'missing exact prior raster')
 return out
def pixels(im):return {(x,y) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]}
def paint(s):
 im=Image.new('RGBA',(16,16));rows=set();pal=s['palette']
 for x,y,run in s['runs']:
  need(1<=x and x+len(run)<=15 and 1<=y<=14 and y not in rows and set(run)<=set(pal)|{'.'},'clipped or wrong row')
  rows.add(y)
  for dx,c in enumerate(run):
   if c!='.':im.putpixel((x+dx,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=pixels(im);need(50<=len(p)<=110,'native opaque count')
 seen={next(iter(p))};q=list(seen)
 for x,y in q:
  for v in ((x-1,y),(x+1,y),(x,y+1),(x,y-1)):
   if v in p and v not in seen:seen.add(v);q.append(v)
 need(seen==p,'disconnected native shape')
 return im
def iou(a,b):
 p=pixels(a);q=pixels(b);scores=[]
 for x in range(-4,5):
  for y in range(-4,5):
   r={(u+x,v+y) for u,v in q};scores.append(len(p&r)/len(p|r))
 return max(scores)
def compare_masks(previous,new):
 pairs=[]
 for a,b in combinations(EXPECTED,2):
  old_iou=iou(previous[a][0],previous[b][0]);new_iou=iou(new[a],new[b])

  pairs.append({'a':a,'b':b,'oldMaximumShiftedJaccard':round(old_iou,6),'newMaximumShiftedJaccard':round(new_iou,6),'reduced':new_iou<old_iou})
 need(sum(p['reduced'] for p in pairs)==5 and any(not p['reduced'] and {p['a'],p['b']}=={'Canopy Barb','Counterglow Wick'} for p in pairs),'exact mixed pair comparison')
 return pairs
def refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'not exact official stock client')
 with ZipFile(client) as z:
  out={}
  for key in ('item/stick','item/string','item/flint','item/blaze_rod','item/charcoal','block/fern'):
   raw=z.read('assets/minecraft/textures/'+key+'.png');im=Image.open(BytesIO(raw)).convert('RGBA')
   need(im.size==(16,16),'stock art not 16');out[key]=digest(raw)
 return out
def box(out,im,x,y,bg,sz,*,silhouette=False):
 a=im
 if silhouette:
  a=Image.new('RGBA',im.size,'#f4ebd3' if bg=='#222731' else '#384147');a.putalpha(im.getchannel('A'))
 if a.size!=(sz,sz):a=a.resize((sz,sz),Image.Resampling.NEAREST)
 t=Image.new('RGB',(sz+8,sz+8),bg);t.paste(a,(4,4),a);out.paste(t,(x,y))
def board(old,new,pairs,out):
 b=Image.new('RGB',(1176,466),'#263037');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((20,13),'ORIGINS / Held botanical, chitin and wick forms',font=font(22,True),fill='#f8ebca')
 oldavg=sum(p['oldMaximumShiftedJaccard'] for p in pairs)/len(pairs)
 newavg=sum(p['newMaximumShiftedJaccard'] for p in pairs)/len(pairs)
 d.text((20,45),f'Exact older drafts vs original 16 × 16 forms. Pairwise shape overlap (shift-aware): {oldavg:.2f} → {newavg:.2f}.',font=font(12),fill='#c3d4cf')
 d.text((20,65),'Five of six pair overlaps improved; Canopy Barb/Wick remains a shape HOLD. No native approval.',font=font(12),fill='#c3d4cf')
 for i,n in enumerate(EXPECTED):
  x=20+i*289;y=94;d.rectangle((x,y,x+265,y+344),fill='#36454c',outline='#5d7075')
  d.text((x+11,y+10),n,font=font(16,True),fill='#f0e8d0')
  id_,f,cat,code=EXPECTED[n]
  d.text((x+11,y+33),f+' · '+cat.replace('_',' ')+' · '+str(code),font=font(10),fill='#baccce')
  d.text((x+11,y+60),'Exact prior',font=font(11),fill='#ccd8d3');d.text((x+135,y+60),'Candidate',font=font(11,True),fill='#f4e3b9')
  box(b,old[n][0],x+11,y+79,'#515560',104);box(b,new[n],x+135,y+79,'#515560',104)
  d.text((x+11,y+204),'True 1× dark/light',font=font(11),fill='#d7dcd4')
  for j,im in enumerate((old[n][0],new[n])):
   for k,bg in enumerate(('#222731','#dfded2')):box(b,im,x+11+j*75+k*26,y+225,bg,16)
  d.text((x+11,y+260),'Shape only, 1×',font=font(11),fill='#d7dcd4')
  for j,im in enumerate((old[n][0],new[n])):
   for k,bg in enumerate(('#222731','#dfded2')):box(b,im,x+11+j*75+k*26,y+280,bg,16,silhouette=True)
  d.text((x+11,y+312),'Review only; no selector.',font=font(10),fill='#c3d3d0')
 b.save(out)
def export(client,dest,board_path):
 need(not dest.exists() and not board_path.exists(),'refuse overwrite')
 previous=old_rasters();stock=refs(client)
 data=json.loads((HERE/'manual.json').read_text())['studies'];need(len(data)==4,'exact four candidates')
 new={}
 for s in data:
  n=s['name'];_,family,cat,code=EXPECTED[n];need((s['family'],s['category'],s['modelId'])==(family,cat,code),'changed new identity')
  new[n]=paint(s)
 need(set(new)==set(EXPECTED),'exact candidate names')
 pairs=compare_masks(previous,new)
 proof={'schema':'origins/stage33-botanical-chitin-visual-candidate-off/1','reviewOnly':True,'priorPINS':PINS,
  'stockClientSHA1':CLIENT,'stockReferenceSHA256':stock,'manualSHA256':digest((HERE/'manual.json').read_bytes()),
  'noNewSelector':True,'existingPackModified':False,'nativeClientVerified':False,'materialIdentityApproved':False,
  'shapePairwiseMetrics':pairs,'items':{}}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for n,im in new.items():
   id_,f,c,code=EXPECTED[n];raw=png(im);p=previous[n][1]
   add('Sprites16/'+id_.split(':')[1]+'.png',raw)
   proof['items'][n]={'identity':id_,'family':f,'category':c,'modelId':code,'fallback':code+1,
    'priorRgbaSHA256':p['rgbaSha256'],'priorQualityHold':p['qualityHold'],'candidatePNG_SHA256':digest(raw),
    'candidateRgbaSHA256':digest(im.tobytes()),'editorialDecision':DECISIONS[n],'visualApproval':False}
  add('Manual.json',(HERE/'manual.json').read_bytes())
  add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(previous,new,pairs,board_path)
 return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('client',type=Path);p.add_argument('dest',type=Path);p.add_argument('board',type=Path)
 a=p.parse_args();export(a.client,a.dest,a.board)
