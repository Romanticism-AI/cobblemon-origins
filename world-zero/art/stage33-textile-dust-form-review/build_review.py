"""Seven held round textile/dust material identities, original alternate 16px studies, no resource pack mutation."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from io import BytesIO
from pathlib import Path
import json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[1]
PRIOR=WORLD/'art/signed_drop_native16_candidates/manual.json'
REPORT=WORLD/'qa/evidence/Stage33-All153-Drop-Art-Review-Offline.json'
PINS={'previousManualSHA256':'3e1faae0cf153c66a0bbd4fc362e68d673b3dba7669708b078915307f84b8480',
      'all153ReportSHA256':'52ccd291e0279a7ebc75957aa5a4f9378f3a69168bbfc4b6de10feee7501fd8e'}
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
EXPECTED={
 'Coiled Fleece':('origins:drop_f048_coiled_fleece','F048','common_specific',641192),
 'Night Pollen':('origins:drop_f049_night_pollen','F049','common_specific',641196),
 'Conductive Tuft':('origins:drop_f056_conductive_tuft','F056','common_specific',641224),
 'Gill Pulp':('origins:drop_f057_gill_pulp','F057','common_specific',641228),
 'Warm Fur':('origins:drop_f073_warm_fur','F073','common_specific',641292),
 'Softfelt Tuft':('origins:drop_f074_softfelt_tuft','F074','common_specific',641296),
 'Scree Meal':('origins:drop_f076_scree_meal','F076','common_specific',641304)}
DECISIONS={
 'Coiled Fleece':'Compact visible fleece curl, distinct from softfelt cloud. May read wool roll or curl rather than exact material.',
 'Night Pollen':'Several pale oval grains, pronounced cluster gaps; may still read seed or dust cluster.',
 'Conductive Tuft':'Upright pointed dark-rooted bristles rather than a feather; detail can read crown/claw at 1x.',
 'Gill Pulp':'Fan-shaped fungus-gill segment with actual radial broad stripes vs generic pulp. May read shell at native scale.',
 'Warm Fur':'Retain prior ragged pelt as editorial preference: new elongated swatch lowers mask overlap but may read orange feather; alternative only.',
 'Softfelt Tuft':'Rounded low doubled plush puff, flattened underside; exact felt texture remains tooltip-level.',
 'Scree Meal':'Broader low grit mound with coarse granular patches; may resemble sand or food dust.'}
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def png(im):
 o=BytesIO();im.save(o,format='PNG',compress_level=9);return o.getvalue()
def points(im):return {(x,y) for x in range(16) for y in range(16) if im.getpixel((x,y))[3]}
def old_rasters():
 need(digest(PRIOR.read_bytes())==PINS['previousManualSHA256'] and digest(REPORT.read_bytes())==PINS['all153ReportSHA256'],'prior exact source pins')
 rr={r['label']:r for r in json.loads(REPORT.read_text())['items'] if r['label'] in EXPECTED}
 need(set(rr)==set(EXPECTED) and all(r['qualityHold'] and not r['visualApproval'] for r in rr.values()),'exact held roster')
 out={}
 for s in json.loads(PRIOR.read_text())['studies']:
  m=s['manual'];n=m['name']
  if n not in EXPECTED:continue
  id_,f,c,code=EXPECTED[n];r=rr[n]
  need((m['family'],m['category'],r['identity'],r['modelId'],r['fallback'])==(f,c,id_,code,code+1),'old exact identity')
  im=Image.new('RGBA',(16,16))
  for y,row in enumerate(m['rows']):
   need(len(row)==16,'old native rows')
   for x,k in enumerate(row):
    if k!='.':im.putpixel((x,y),tuple(bytes.fromhex(m['palette'][k]))+(255,))
  need(digest(im.tobytes())==r['rgbaSha256'],'old RGBA must match published prior')
  out[n]=(im,r)
 need(set(out)==set(EXPECTED),'old exact roster')
 return out
def paint(s):
 im=Image.new('RGBA',(16,16));pal=s['palette'];seen=set()
 for x,y,r in s['runs']:
  need(1<=x and x+len(r)<=15 and 1<=y<=14 and y not in seen and set(r)<=set(pal)|{'.'},'clipped or invalid native row')
  seen.add(y)
  for k,c in enumerate(r):
   if c!='.':im.putpixel((x+k,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=points(im);need(60<=len(p)<=140,'unexpected opaque area')
 seen={next(iter(p))};q=list(seen)
 for x,y in q:
  for a in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if a in p and a not in seen:seen.add(a);q.append(a)
 need(seen==p,'disconnected shape')
 return im
def shifted_iou(a,b):
 p,q=points(a),points(b);values=[]
 for x in range(-4,5):
  for y in range(-4,5):
   r={(u+x,v+y) for u,v in q};values.append(len(p&r)/len(p|r))
 return max(values)
def metrics(old,new):
 rows=[]
 for a,b in combinations(EXPECTED,2):
  i=shifted_iou(old[a][0],old[b][0]);j=shifted_iou(new[a],new[b])
  rows.append({'a':a,'b':b,'oldMaximumShiftedJaccard':round(i,6),'newMaximumShiftedJaccard':round(j,6),'reduced':j<i})
 # All pair-shape comparisons lower; this does not choose the replacement.
 need(sum(r['reduced'] for r in rows)==21,'expected exact reduced structural pairs')
 return rows
def refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact stock client required')
 with ZipFile(client) as z:
  out={}
  for name in ('item/leather','item/string','item/gunpowder','item/glowstone_dust','block/white_wool','block/pink_wool','block/brown_mushroom'):
   raw=z.read('assets/minecraft/textures/'+name+'.png');im=Image.open(BytesIO(raw))
   need(im.width==16 and im.height%16==0,'stock texture width/frames changed')
   out[name]=digest(raw)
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
 d.text((18,12),'ORIGINS / tuft, pulp and dust form review',font=font(22,True),fill='#f7ecd2')
 a=sum(r['oldMaximumShiftedJaccard'] for r in rows)/len(rows);c=sum(r['newMaximumShiftedJaccard'] for r in rows)/len(rows)
 d.text((18,44),f'Exact earlier 16px art vs hand-drawn alternatives · 21/21 pair overlaps reduced · mean {a:.2f} → {c:.2f}',
        font=font(13),fill='#c6d6d1')
 d.text((18,66),'Warm Fur prior pelt retained on aesthetic grounds; lower shape overlap does not approve the alternatives.',
        font=font(12),fill='#c6d6d1')
 for i,n in enumerate(EXPECTED):
  x=18+(i%4)*283;y=95+(i//4)*363;d.rectangle((x,y,x+265,y+349),fill='#36454d',outline='#62737c')
  d.text((x+10,y+11),n,font=font(16,True),fill='#f0e6cb')
  _,f,c,code=EXPECTED[n]
  d.text((x+10,y+34),c.replace('_',' ')+' · '+str(code),font=font(11),fill='#bdd1d0')
  d.text((x+10,y+59),'Exact prior',font=font(11),fill='#d2ded9');d.text((x+135,y+59),'Candidate',font=font(11,True),fill='#f7e8bd')
  tile(b,old[n][0],x+10,y+79,'#535760',104);tile(b,new[n],x+135,y+79,'#535760',104)
  d.text((x+10,y+206),'True 1× dark / light',font=font(11),fill='#d7dcd4')
  for j,im in enumerate((old[n][0],new[n])):
   for k,bg in enumerate(('#222731','#dfded2')):tile(b,im,x+10+j*77+k*26,y+225,bg,16)
  d.text((x+10,y+261),'Shape only · 1×',font=font(11),fill='#d7dcd4')
  for j,im in enumerate((old[n][0],new[n])):
   for k,bg in enumerate(('#222731','#dfded2')):tile(b,im,x+10+j*77+k*26,y+280,bg,16,True)
  d.text((x+10,y+322),'Visual review only; no selector.',font=font(10),fill='#bdceca')
 b.save(path)
def export(client,dest,board_path):
 need(not dest.exists() and not board_path.exists(),'refuse overwrite')
 old=old_rasters();stock=refs(client);data=json.loads((HERE/'manual.json').read_text())['studies']
 need(len(data)==7,'exact candidate count')
 new={}
 for s in data:
  n=s['name'];_,f,c,code=EXPECTED[n];need((s['family'],s['category'],s['modelId'])==(f,c,code),'changed source drawing identity')
  new[n]=paint(s)
 need(set(new)==set(EXPECTED),'exact candidate keys')
 rows=metrics(old,new)
 proof={'schema':'origins/stage33-textile-dust-native-form-off/1','reviewOnly':True,'priorPins':PINS,'stockClientSHA1':CLIENT,'stockReferenceSHA256':stock,
  'manualSHA256':digest((HERE/'manual.json').read_bytes()),'metrics':rows,'newSelectorAllocated':False,'priorPackModified':False,'nativeClientVerified':False,'items':{}}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for n,im in new.items():
   id_,f,c,code=EXPECTED[n];raw=png(im);r=old[n][1]
   add('Sprites16/'+id_.split(':')[1]+'.png',raw)
   proof['items'][n]={'identity':id_,'sourceDrawingFamily':f,'sharedFamilyNotExclusive':c=='common_shared','category':c,'modelId':code,'fallback':code+1,
       'priorRGBA_SHA256':r['rgbaSha256'],'priorQualityHold':r['qualityHold'],'candidatePNG_SHA256':digest(raw),
       'editorialDecision':DECISIONS[n],'visualApproval':False}
  add('Manual.json',(HERE/'manual.json').read_bytes())
  add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(old,new,rows,board_path);return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('client',type=Path);p.add_argument('dest',type=Path);p.add_argument('board',type=Path)
 a=p.parse_args();export(a.client,a.dest,a.board)
