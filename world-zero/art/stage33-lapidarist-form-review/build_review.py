"""Seven held rare material identities; nine exact native alternate forms; no active pack mutation."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from io import BytesIO
from pathlib import Path
import json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[1]
PRIOR=WORLD/'art/signed_drop_native16_candidates/manual.json';ALT=WORLD/'art/material_native_alternatives/manual.json'
REPORT=WORLD/'qa/evidence/Stage33-All153-Drop-Art-Review-Offline.json'
PINS={'previousManualSHA256':'3e1faae0cf153c66a0bbd4fc362e68d673b3dba7669708b078915307f84b8480',
      'materialAlternativeSHA256':'fa9c791ce509644e13e1a3525534353245899048deea4d845ab56ba183c18553',
      'all153ReportSHA256':'52ccd291e0279a7ebc75957aa5a4f9378f3a69168bbfc4b6de10feee7501fd8e'}
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
EXPECTED={
 'Scentstone Nodule':('origins:drop_f028_scentstone_nodule','F028',641114),
 'Cloudglass Needle':('origins:drop_f030_cloudglass_needle','F030',641122),
 'Magnetite Scale':('origins:drop_f033_magnetite_scale','F033',641134),
 'Scentglass Lens':('origins:drop_f073_scentglass_lens','F073',641294),
 'Hollow Hornstone':('origins:drop_f075_hollow_hornstone','F075',641302),
 'Fault Eyelet':('origins:drop_f089_fault_eyelet','F089',641358),
 'Boreweight':('origins:drop_f090_boreweight','F090',641362)}
DECISIONS={
 'Scentstone Nodule':'Filled mineral depression avoids smooth ring, but can still read a bowl. Retain existing exact stage33 review source; no preferred replacement.',
 'Cloudglass Needle':'Retain previous thin diagonal needle as editorial preference: vertical new needle remains clear but less convincingly slim.',
 'Magnetite Scale':'New pointed overlapping metal scale is less coin-like than prior stage33 alternate. Earlier older art preference remains unchanged; no automatic replacement.',
 'Scentglass Lens':'New 16/32 polished filled disk reads glass more than medal, but gem ambiguity remains. Independently authored 32 preference for form detail only; native slot held.',
 'Hollow Hornstone':'New hollow rim and longer crooked tail are comparable; prior source remains preserved, and earlier longer-horn preference is not superseded.',
 'Fault Eyelet':'16 angular stone aperture reads hardware. Independent 32 makes thick chipped rim and shadowed aperture more specific; still a generic ring at 1x.',
 'Boreweight':'Flat inset collar, heavier lower taper rather than tiny loop; pendant ambiguity remains.'}
ALT_NAMES={'Scentstone Nodule','Magnetite Scale','Hollow Hornstone'}
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def png(im):
 o=BytesIO();im.save(o,format='PNG',compress_level=9);return o.getvalue()
def points(im):return {(x,y) for x in range(im.width) for y in range(im.height) if im.getpixel((x,y))[3]}
def old_rasters():
 need(digest(PRIOR.read_bytes())==PINS['previousManualSHA256'] and digest(ALT.read_bytes())==PINS['materialAlternativeSHA256'] and digest(REPORT.read_bytes())==PINS['all153ReportSHA256'],'exact prior sources')
 rr={r['label']:r for r in json.loads(REPORT.read_text())['items'] if r['label'] in EXPECTED}
 need(set(rr)==set(EXPECTED) and all(r['qualityHold'] and not r['visualApproval'] for r in rr.values()),'exact held roster')
 out={}
 for p in (PRIOR,ALT):
  for s in json.loads(p.read_text())['studies']:
   m=s['manual'];n=m['name']
   if n not in EXPECTED or ((n in ALT_NAMES)!=(p==ALT)):continue
   id_,f,code=EXPECTED[n];r=rr[n]
   need((r['identity'],r['category'],r['modelId'],r['fallback'])==(id_,'rare_signature',code,code+1),'exact prior identity')
   if p==PRIOR:need(m['family']==f and m['category']=='rare_signature','old canonical family')
   else:need(r['source']=='material_native_alternatives/manual.json','exact stage33 alternate source')
   im=Image.new('RGBA',(16,16))
   for y,row in enumerate(m['rows']):
    need(len(row)==16,'old native rows')
    for x,k in enumerate(row):
     if k!='.':im.putpixel((x,y),tuple(bytes.fromhex(m['palette'][k]))+(255,))
   need(digest(im.tobytes())==r['rgbaSha256'],'exact stage33 old RGBA')
   out[n]=(im,r)
 need(set(out)==set(EXPECTED),'prior source roster')
 return out
def paint(s):
 size=s['size'];need(size in (16,32),'native size');im=Image.new('RGBA',(size,size));pal=s['palette'];seen=set()
 for x,y,r in s['runs']:
  need(1<=x and x+len(r)<=size-1 and 1<=y<size-1 and y not in seen and set(r)<=set(pal)|{'.'},'clipped or invalid native row')
  seen.add(y)
  for k,c in enumerate(r):
   if c!='.':im.putpixel((x+k,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=points(im);need(40<=len(p)<=(size*size*.75),'opaque area')
 seen={next(iter(p))};q=list(seen)
 for x,y in q:
  for a in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if a in p and a not in seen:seen.add(a);q.append(a)
 need(seen==p,'disconnected shape')
 return im
def iou(a,b):
 p,q=points(a),points(b);r=[]
 for x in range(-4,5):
  for y in range(-4,5):
   k={(u+x,v+y) for u,v in q};r.append(len(p&k)/len(p|k))
 return max(r)
def metrics(old,new):
 rows=[]
 for a,b in combinations(EXPECTED,2):
  i=iou(old[a][0],old[b][0]);j=iou(new[a+'_16'],new[b+'_16'])
  rows.append({'a':a,'b':b,'oldMaximumShiftedJaccard':round(i,6),'newMaximumShiftedJaccard':round(j,6),'reduced':j<i})
 need(sum(r['reduced'] for r in rows)==12,'exact mixed shape cohort, no claim all improved')
 return rows
def refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact stock client required')
 with ZipFile(client) as z:
  out={}
  for n in ('item/flint','item/iron_nugget','item/amethyst_shard','item/goat_horn','item/spyglass','item/iron_ingot'):
   raw=z.read('assets/minecraft/textures/'+n+'.png');im=Image.open(BytesIO(raw));need(im.width==16 and im.height%16==0,'stock texture frames/size')
   out[n]=digest(raw)
 return out
def tile(out,im,x,y,bg,size,shape=False):
 a=im
 if shape:
  a=Image.new('RGBA',im.size,'#f4ebd3' if bg=='#222731' else '#384147');a.putalpha(im.getchannel('A'))
 if a.size!=(size,size):a=a.resize((size,size),Image.Resampling.NEAREST)
 p=Image.new('RGB',(size+8,size+8),bg);p.paste(a,(4,4),a);out.paste(p,(x,y))
def board(old,new,rows,path):
 b=Image.new('RGB',(1160,828),'#263038');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((18,12),'ORIGINS / rare mineral and hardware forms',font=font(22,True),fill='#f7ecd4')
 a=sum(r['oldMaximumShiftedJaccard'] for r in rows)/len(rows);c=sum(r['newMaximumShiftedJaccard'] for r in rows)/len(rows)
 d.text((18,44),f'Exact stage33 prior 16px raster vs new 16px · 12/21 pair overlaps lower · mean {a:.2f} → {c:.2f}',
        font=font(13),fill='#c6d6d1')
 d.text((18,66),'Mixed result: retain previous thin Cloudglass Needle, separate 32px lens/eyelet studies; no automatic replacement.',font=font(12),fill='#c6d6d1')
 for i,n in enumerate(EXPECTED):
  x=18+(i%4)*283;y=95+(i//4)*363;d.rectangle((x,y,x+265,y+349),fill='#36454d',outline='#62737c')
  d.text((x+10,y+11),n,font=font(16,True),fill='#f0e6cb');_,f,code=EXPECTED[n]
  d.text((x+10,y+34),f+' · rare_signature · '+str(code),font=font(10),fill='#bdd1d0')
  d.text((x+10,y+59),'Exact prior',font=font(11),fill='#d2ded9');d.text((x+135,y+59),'Candidate 16',font=font(11,True),fill='#f7e8bd')
  tile(b,old[n][0],x+10,y+79,'#535760',104);tile(b,new[n+'_16'],x+135,y+79,'#535760',104)
  d.text((x+10,y+206),'True 1× dark / light',font=font(11),fill='#d7dcd4')
  for j,im in enumerate((old[n][0],new[n+'_16'])):
   for k,bg in enumerate(('#222731','#dfded2')):tile(b,im,x+10+j*77+k*26,y+225,bg,16)
  d.text((x+10,y+261),'Shape only · 1×',font=font(11),fill='#d7dcd4')
  for j,im in enumerate((old[n][0],new[n+'_16'])):
   for k,bg in enumerate(('#222731','#dfded2')):tile(b,im,x+10+j*77+k*26,y+280,bg,16,True)
  d.text((x+10,y+322),'Visual review only; no selector.',font=font(10),fill='#bdceca')
 b.save(path)
def board32(old,new,path):
 b=Image.new('RGB',(700,415),'#263038');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((18,12),'ORIGINS / independently drawn 32px studies',font=font(22,True),fill='#f7ecd4')
 d.text((18,44),'Original 16, independent 32 and its nearest 16px projection. No native mount.',font=font(12),fill='#c4d5d1')
 for i,n in enumerate(('Scentglass Lens','Fault Eyelet')):
  x=18+i*340;y=80;d.rectangle((x,y,x+320,y+315),fill='#36454d',outline='#65727a')
  d.text((x+12,y+10),n,font=font(16,True),fill='#f2e9cf')
  for j,(k,label) in enumerate(((n+'_16','new 16'),(n+'_32','new hand 32'))):
   d.text((x+12+j*150,y+33),label,font=font(11),fill='#c7d6d0')
   tile(b,new[k],x+12+j*150,y+52,'#515760',128)
  d.text((x+12,y+190),'True native 1×',font=font(11),fill='#cbd8d2')
  for j,k in enumerate((n+'_16',n+'_32')):
   im=new[k]
   for q,bg in enumerate(('#222731','#dfded2')):tile(b,im,x+12+j*150+q*43,y+209,bg,im.width)
  d.text((x+12,y+262),'32 → 16 nearest diagnostic',font=font(11),fill='#cbd8d2')
  tile(b,new[n+'_32'],x+206,y+252,'#222731',16)
  tile(b,new[n+'_32'],x+232,y+252,'#dfded2',16)
 b.save(path)

def export(client,dest,comparison,comparison32):
 need(not any(p.exists() for p in (dest,comparison,comparison32)),'refuse overwrite')
 old=old_rasters();stock=refs(client);data=json.loads((HERE/'manual.json').read_text())['studies'];need(len(data)==9,'nine exact variants')
 new={}
 for s in data:
  n=s['name'];id_,f,code=EXPECTED[n];need((s['family'],s['category'],s['modelId'])==(f,'rare_signature',code),'changed candidate identity')
  new[n+'_'+str(s['size'])]=paint(s)
 need(set(new)=={n+'_16' for n in EXPECTED}|{'Scentglass Lens_32','Fault Eyelet_32'},'exact candidate roster')
 for n in ('Scentglass Lens','Fault Eyelet'):
  need(new[n+'_16'].resize((32,32),Image.Resampling.NEAREST).tobytes()!=new[n+'_32'].tobytes(),'32 must be drawn, not scaled')
 rows=metrics(old,new);proof={'schema':'origins/stage33-rare-mineral-and-hardware-native-off/1','reviewOnly':True,'priorPins':PINS,'stockClientSHA1':CLIENT,'stockReferenceSHA256':stock,
  'manualSHA256':digest((HERE/'manual.json').read_bytes()),'metrics16Only':rows,'newSelectorAllocated':False,'priorPackModified':False,'nativeClientVerified':False,'items':{}}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for n,(prev,r) in old.items():
   id_,f,code=EXPECTED[n];variants={}
   for size in (16,32):
    key=n+'_'+str(size)
    if key not in new:continue
    im=new[key];raw=png(im);add(f'Sprites{size}/'+id_.split(':')[1]+'.png',raw);variants[str(size)]={'pngSHA256':digest(raw),'rgbaSHA256':digest(im.tobytes())}
   proof['items'][n]={'identity':id_,'family':f,'category':'rare_signature','modelId':code,'fallback':code+1,'priorStage33RgbaSHA256':r['rgbaSha256'],
     'priorQualityHold':r['qualityHold'],'priorArtSource':r['source'],'candidateNativeSizes':variants,'decision':DECISIONS[n],'visualApproval':False}
  add('Manual.json',(HERE/'manual.json').read_bytes());add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(old,new,rows,comparison);board32(old,new,comparison32);return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('client','dest','comparison','comparison32'):p.add_argument(k,type=Path)
 a=p.parse_args();export(a.client,a.dest,a.comparison,a.comparison32)
