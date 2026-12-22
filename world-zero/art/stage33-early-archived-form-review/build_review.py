"""Six archived proposal-only held forms; exact mixed native prior16/32 vs original alternatives."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from io import BytesIO
from pathlib import Path
import json,sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[1];ART=WORLD/'art'
sys.path.insert(0,str(ART))
from pixel_studio_drops import DROP_STUDIES
from pixel_studio_seed import glyph
from archived_water_drop_redraw import draw,ENGLISH
PINS={
'qa/evidence/Stage33-All153-Drop-Art-Review-Offline.json':'52ccd291e0279a7ebc75957aa5a4f9378f3a69168bbfc4b6de10feee7501fd8e',
'art/pixel_studio_drops.py':'93420b27df18ffb64c5a8e6ba59b9f2b76c91378712a03d22b93d0edad17ae86',
'art/pixel_studio_seed.py':'ad1cf3527e7a7aa913fb462b7cced1aa7c9f4f728fa355611d33a2bc0613cae5',
'art/archived_water_drop_redraw.py':'280d263bdbbbe906b904cb2ff677a1a9feccde94337aae3127e36c27fbacf2e4',
'art/proposal_drop_identity_hand32/manual.json':'c62b7e0cfd151b1a79384803689612df596c6020df7f1826c6b0b044da357e28'}
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
EXPECTED={
 'Basalt Knuckle':('origins:drop_f001_basalt_knuckle','F001','rare_signature',642006,16),
 'Magikarp Scale':('origins:drop_f003_magikarp_scale','F003','common_specific',642012,16),
 'Colored Feather':('origins:drop_f004_colored_feather','F004','rare_signature',642018,32),
 'Psyduck Bill':('origins:drop_f005_psyduck_bill','F005','rare_signature',642022,16),
 'Rat Tail':('origins:drop_f006_rat_tail','F006','common_specific',642024,32),
 'Chime Tongue':('origins:drop_f010_chime_tongue','F010','common_specific',642040,32)}
DECISIONS={
 'Basalt Knuckle':'Retain prior warm contrast and irregular existing knuckle: candidate emphasizes four raised basalt ridges but reads generic rubble.',
 'Magikarp Scale':'Candidate curved growth arcs clearer than plain oval, still shell ambiguity; preserve previous 16 and earlier 32 review.',
 'Colored Feather':'Retain prior independent 32 feather for richer distinct vane/barb detail; true 16 alternative more compact but less expressive.',
 'Psyduck Bill':'Retain prior compact side profile as smallest-read preference. New 16 and independently drawn 32 add nostril/mouth seam but can still read shoe-like.',
 'Rat Tail':'Retain prior curved segmented 32; new 16 taper/curl is clearer than generic cord but thinner muted segmentation.',
 'Chime Tongue':'Retain prior 32 weighted bell clapper for proportional socket, shaft and strike head; 16 alternative is simpler and may read pendant.'}
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def png(im):
 o=BytesIO();im.save(o,format='PNG',compress_level=9);return o.getvalue()
def points(im):return {(x,y) for x in range(im.width) for y in range(im.height) if im.getpixel((x,y))[3]}
def old_rasters():
 need(all(digest((WORLD/p).read_bytes())==h for p,h in PINS.items()),'exact prior source/report pins')
 report=json.loads((WORLD/'qa/evidence/Stage33-All153-Drop-Art-Review-Offline.json').read_text())
 rr={r['label']:r for r in report['items'] if r['label'] in EXPECTED}
 need(set(rr)==set(EXPECTED) and all(r['qualityHold'] and not r['visualApproval'] and r['origin']=='proposal_only' for r in rr.values()),'exact proposal holds')
 out={n:glyph(rs,p) for _,n,rs,p,_ in DROP_STUDIES if n=='Basalt Knuckle'}
 for k in (41,251):out[ENGLISH[k]]=draw(k,16)
 for row in json.loads((ART/'proposal_drop_identity_hand32/manual.json').read_text())['studies']:
  n=row['label']
  if n not in ('Colored Feather','Rat Tail','Chime Tongue'):continue
  id_,f,c,code,size=EXPECTED[n]
  need((row['identity'],row['family'],row['category'],row['candidateModelIdWitness'])==(id_,f,c,code),'exact previous native32 proposal')
  a=row['art'];im=Image.new('RGBA',(32,32))
  for y,r in enumerate(a['rows']):
   need(len(r)==32,'prior rows')
   for x,k in enumerate(r):
    if k!='.':im.putpixel((x,y),tuple(bytes.fromhex(a['palette'][k][1:]))+(255,))
  need(digest(im.tobytes())==a['rgbaSHA256'],'prior exact literal32')
  out[n]=im
 need(set(out)==set(EXPECTED),'mixed previous roster exact')
 for n,im in out.items():
  id_,f,c,code,size=EXPECTED[n];r=rr[n]
  need(im.size==(size,size) and digest(im.tobytes())==r['rgbaSha256'],'actual prior stage33 RGBA')
  need((r['identity'],r['category'],r['modelId'],r['fallback'],r['size'])==(id_,c,code,code+1,size),'exact prior descriptor')
 return {n:(im,rr[n]) for n,im in out.items()}
def paint(s):
 size=s['size'];need(size in (16,32),'native size');im=Image.new('RGBA',(size,size));pal=s['palette'];seen=set()
 for x,y,r in s['runs']:
  need(1<=x and x+len(r)<=size-1 and 1<=y<size-1 and y not in seen and set(r)<=set(pal)|{'.'},'clipped or invalid native row')
  seen.add(y)
  for k,c in enumerate(r):
   if c!='.':im.putpixel((x+k,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=points(im);need(50<=len(p)<=(size*size*.75),'bad opaque area')
 seen={next(iter(p))};q=list(seen)
 for x,y in q:
  for a in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if a in p and a not in seen:seen.add(a);q.append(a)
 need(seen==p,'disconnected shape')
 return im
def iou(a,b):
 p,q=points(a),points(b);scores=[]
 need(a.width==b.width==16,'do not conflate native 32 and 16 masks')
 for x in range(-4,5):
  for y in range(-4,5):
   r={(u+x,v+y) for u,v in q};scores.append(len(p&r)/len(p|r))
 return max(scores)
def metrics(old,new):
 rows=[]
 for a,b in combinations([n for n in EXPECTED if EXPECTED[n][-1]==16],2):
  i=iou(old[a][0],old[b][0]);j=iou(new[a+'_16'],new[b+'_16'])
  rows.append({'a':a,'b':b,'oldMaximumShiftedJaccard':round(i,6),'newMaximumShiftedJaccard':round(j,6),'reduced':j<i})
 need(len(rows)==3 and sum(r['reduced'] for r in rows)==1,'honest mixed same-size comparison')
 return rows
def refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact official stock client required')
 with ZipFile(client) as z:
  out={}
  for n in ('block/basalt_side','item/feather','item/string','item/bone','item/raw_copper','item/honey_bottle','block/bell_top'):
   raw=z.read('assets/minecraft/textures/'+n+'.png');im=Image.open(BytesIO(raw));need(im.width==16 and im.height%16==0,'stock texture size')
   out[n]=digest(raw)
 return out
def tile(out,im,x,y,bg,size):
 a=im if im.size==(size,size) else im.resize((size,size),Image.Resampling.NEAREST)
 p=Image.new('RGB',(size+8,size+8),bg);p.paste(a,(4,4),a);out.paste(p,(x,y))
def board(old,new,rows,path):
 b=Image.new('RGB',(1120,842),'#263038');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((18,12),'ORIGINS / six early archived proposal identities',font=font(22,True),fill='#f7ecd4')
 d.text((18,44),'Actual stage33 previous 16/32 px drafts vs new native16 alternatives. Exact size retained in true inventory samples.',
  font=font(13),fill='#c6d6d1')
 d.text((18,65),'Only three old16 pair comparisons apply (one reduced). Native32 prior forms are not treated as 16px sources.',
  font=font(12),fill='#c6d6d1')
 for i,n in enumerate(EXPECTED):
  x=18+(i%3)*367;y=95+(i//3)*363;d.rectangle((x,y,x+346,y+349),fill='#36454d',outline='#65727a')
  prev=old[n][0];size=prev.width
  d.text((x+10,y+11),n,font=font(17,True),fill='#f0e6cb');_,f,c,code,_=EXPECTED[n]
  d.text((x+10,y+34),f+' · '+c.replace('_',' ')+' · '+str(code),font=font(11),fill='#bdd1d0')
  d.text((x+10,y+60),'Exact prior '+str(size),font=font(11),fill='#d2ded9');d.text((x+166,y+60),'Candidate 16',font=font(11,True),fill='#f7e8bd')
  tile(b,prev,x+10,y+79,'#535760',128);tile(b,new[n+'_16'],x+166,y+79,'#535760',128)
  d.text((x+10,y+222),'Native 1× dark / light',font=font(11),fill='#d7dcd4')
  for j,im in enumerate((prev,new[n+'_16'])):
   for k,bg in enumerate(('#222731','#dfded2')):tile(b,im,x+10+j*156+k*43,y+243,bg,im.width)
  if size==32:
   d.text((x+10,y+294),'Prior 32→16 nearest projection',font=font(11),fill='#d7dcd4')
   tile(b,prev,x+220,y+287,'#222731',16);tile(b,prev,x+246,y+287,'#dfded2',16)
  d.text((x+10,y+324),'Prior retained; proposal-only alternative.',font=font(11),fill='#bdceca')
 b.save(path)
def board_bill(old,new,path):
 b=Image.new('RGB',(620,365),'#263038');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((18,12),'Psyduck Bill / additional 32px study',font=font(20,True),fill='#f7ecd4')
 d.text((18,46),'Prior compact16 remains preferred; new independently drawn 32 still review-only.',font=font(12),fill='#c6d6d1')
 for j,(label,im) in enumerate((('Exact prior 16',old['Psyduck Bill'][0]),('New 16',new['Psyduck Bill_16']),('New hand32',new['Psyduck Bill_32']))):
  x=18+j*200;y=80;d.rectangle((x,y,x+184,y+268),fill='#36454d',outline='#626f77')
  d.text((x+10,y+10),label,font=font(13,True),fill='#e8e2cd');tile(b,im,x+20,y+37,'#535760',128)
  d.text((x+10,y+181),'Native 1×',font=font(11),fill='#c4d5ce')
  for q,bg in enumerate(('#222731','#dfded2')):tile(b,im,x+10+q*43,y+201,bg,im.width)
  if im.width==32:tile(b,im,x+111,y+201,'#222731',16);d.text((x+10,y+244),'32→16 projection at right',font=font(9),fill='#c4d5ce')
 b.save(path)
def export(client,dest,comparison,bill):
 need(not any(p.exists() for p in (dest,comparison,bill)),'refuse overwrite')
 old=old_rasters();stock=refs(client);data=json.loads((HERE/'manual.json').read_text())['studies'];need(len(data)==7,'7 exact variants')
 new={}
 for s in data:
  n=s['name'];_,f,c,code,_=EXPECTED[n];need((s['family'],s['category'],s['modelId'])==(f,c,code),'new proposal identity unchanged')
  new[n+'_'+str(s['size'])]=paint(s)
 need(set(new)=={n+'_16' for n in EXPECTED}|{'Psyduck Bill_32'},'exact alternate roster')
 need(new['Psyduck Bill_16'].resize((32,32),Image.Resampling.NEAREST).tobytes()!=new['Psyduck Bill_32'].tobytes(),'independently drawn32')
 rows=metrics(old,new);proof={'schema':'origins/stage33-early-archived-native-off/1','reviewOnly':True,'sourcePins':PINS,'stockClientSHA1':CLIENT,'stockReferencesSHA256':stock,
  'manualSHA256':digest((HERE/'manual.json').read_bytes()),'sameNative16PairMetrics':rows,'noCrossSizeMaskClaim':True,'priorPackModified':False,'newSelectorAllocated':False,'nativeClientVerified':False,'items':{}}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for n,(im,r) in old.items():
   id_,f,c,code,size=EXPECTED[n];variants={}
   for sz in (16,32):
    k=n+'_'+str(sz)
    if k not in new:continue
    raw=png(new[k]);add(f'Sprites{sz}/'+id_.split(':')[1]+'.png',raw);variants[str(sz)]={'pngSHA256':digest(raw),'rgbaSHA256':digest(new[k].tobytes())}
   proof['items'][n]={'identity':id_,'family':f,'category':c,'origin':'proposal_only','modelId':code,'fallback':code+1,
    'priorSize':size,'priorArtSource':r['source'],'priorRgbaSHA256':r['rgbaSha256'],'priorQualityHold':r['qualityHold'],
    'candidateNativeSizes':variants,'editorialDecision':DECISIONS[n],'visualApproval':False,'priorRetained':True}
  add('Manual.json',(HERE/'manual.json').read_bytes());add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(old,new,rows,comparison);board_bill(old,new,bill);return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('client','dest','comparison','bill'):p.add_argument(k,type=Path)
 a=p.parse_args();export(a.client,a.dest,a.comparison,a.bill)
