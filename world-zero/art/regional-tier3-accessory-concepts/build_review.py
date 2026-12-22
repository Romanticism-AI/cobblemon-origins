"""Fifteen original Tier III accessory and shield inventory concepts; no equipped model."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,re,sys
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
from importlib.util import spec_from_file_location,module_from_spec
_spec=spec_from_file_location('tier1_role_helpers',HERE.parent/'regional-tier1-role-weapon-concepts/build_review.py')
_helper=module_from_spec(_spec);_spec.loader.exec_module(_helper)
components,points,tile=_helper.components,_helper.points,_helper.tile
INDEX='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
TIER2_SHA='3bced793eaef973a2e4de065c25a99e8c754ba298fe3e3223d193ed9f295f59e'
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
PREFIX={'Articuno':'Iceglass','Zapdos':'Thunderhead','Moltres':'Ashen'}
SUFFIX={'necklace':'Keeper Pendant','ring_offense':'Vanguard Seal','ring_defense':'Sentinel Ring','relic':'Realm Relic','shield':'Warden Shield'}
CARRIERS={s:'heart_of_the_sea' for s in SUFFIX};CARRIERS['shield']='shield'
REFS=('item/bone','item/string','item/lead','item/clock_00','item/compass_16','item/copper_ingot','item/iron_ingot','item/amethyst_shard','entity/shield_base')
def need(v,m):
 if not v:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def paint(s,pal):
 need(all(re.fullmatch('[a-f0-9]{6}',v) for v in pal.values()),'RGB')
 im=Image.new('RGBA',(16,16));seen=set()
 for x,y,r in s['runs']:
  need(1<=x and x+len(r)<=15 and 1<=y<=14 and y not in seen and set(r)<=set(pal)|{'.'},'clipped row')
  seen.add(y)
  for dx,c in enumerate(r):
   if c!='.':im.putpixel((x+dx,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=points(im)
 need(50<=len(p)<=175 and len(components(p,False))==1,'bad connected form '+s['label'])
 if s['slot']=='ring':
  t={(x,y) for x in range(16) for y in range(16)}-p;holes=components(t,False);need(len(holes)==2 and min(map(len,holes))>=12,'missing real ring aperture')
 return im
def roster(index):
 raw=index.read_bytes();need(digest(raw)==INDEX,'exact native index');j=json.loads(raw);need(j['nativeIssuance'] is False and len(j['rows'])==126,'inactive index')
 rr={r['identity']:r for r in j['rows']};need(len(rr)==126,'unique source identities')
 d=json.loads((HERE/'manual.json').read_text());need(d['conceptOnly'] and len(d['studies'])==15,'exact concept scope')
 out=[];seen=set()
 for s in d['studies']:
  realm,slot=s['realm'],s['slot'];key=s['affixGroup'] or slot;label=PREFIX[realm]+' '+SUFFIX[key];id_='origins_equipment:'+realm.lower()+'/'+label.lower().replace(' ','_')
  need((s['label'],s['identityDraft'])==(label,id_) and (realm,key) not in seen,'identity mismatch')
  r=rr[id_]
  need((r['label'],r['slot'],r['tier'],r['roleMask'],r['requiredLevel'],r['nativeCarrierProposal'],r['affixGroup'])==(label,slot,3,1 if slot=='shield' else 31,7,'minecraft:'+CARRIERS[key],s['affixGroup']),'exact armor tag mismatch')
  seen.add((realm,key));out.append((s,paint(s,d['palettes'][realm]),r))
 return out
def refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact client')
 out={}
 with ZipFile(client) as z:
  for ref in REFS:
   raw=z.read('assets/minecraft/textures/'+ref+'.png');im=Image.open(BytesIO(raw));need(im.width==16 and im.height%16==0 or ref=='entity/shield_base' and im.size==(64,64),'stock dimensions')
   out[ref]=digest(raw)
 return out
def overlap(p,q):
 return max(len(p&r)/len(p|r) for x in range(-3,4) for y in range(-3,4) for r in [{(a+x,b+y) for a,b in q}])
def metrics(rows):
 out=[];by={(s['realm'],s['affixGroup'] or s['slot']):im for s,im,r in rows}
 for slot in SUFFIX:
  for a,b in combinations(PREFIX,2):
   v=overlap(points(by[a,slot]),points(by[b,slot]));need(v<1,'same slot identical shape')
   out.append({'slot':slot,'a':a,'b':b,'maximumShiftedJaccard':round(v,6)})
 for realm in PREFIX:
  v=overlap(points(by[realm,'ring_offense']),points(by[realm,'ring_defense']));need(v<.87,'offense-defense ring outlines too close')
  out.append({'slot':'ring_offense_defense','a':realm,'b':realm,'maximumShiftedJaccard':round(v,6)})
 return out
def tier2_metrics(rows):
 raw=(HERE.parent/'regional-tier2-accessory-concepts/manual.json').read_bytes()
 need(digest(raw)==TIER2_SHA,'exact prior accessory source')
 prior=json.loads(raw);by={(s['realm'],s['affixGroup'] or s['slot']):s for s in prior['studies']};out=[]
 for s,im,_ in rows:
  q=by[s['realm'],s['affixGroup'] or s['slot']];old=paint(q,prior['palettes'][q['realm']])
  v=overlap(points(im),points(old));need(v<1,'identical prior tier silhouette')
  out.append({'realm':s['realm'],'slot':s['affixGroup'] or s['slot'],'tier2':q['label'],'tier3':s['label'],'maximumShiftedJaccard':round(v,6)})
 return out
def png(im):
 b=BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def board(rows,p):
 b=Image.new('RGB',(1340,800),'#27333b');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((24,12),'ORIGINS / Tier III auxiliary equipment concepts',font=font(24,True),fill='#f7ecd1')
 d.text((24,48),'15 original hand-keyed native 16 × 16 icons. Distinct offense/defense rings, pendants, relics, shields; no selector.',font=font(13),fill='#c2d4d3')
 for i,(s,im,r) in enumerate(rows):
  row=i//5;j=i%5;x=24+j*262;y=102+row*232
  if j==0:d.text((24,y-20),s['realm'].upper(),font=font(13,True),fill='#dbe5df')
  d.rectangle((x,y,x+246,y+210),fill='#38474e',outline='#62767e')
  d.text((x+10,y+9),s['label'],font=font(13,True),fill='#f3e9d1')
  d.text((x+10,y+29),(s['affixGroup'] or s['slot']).upper(),font=font(10),fill='#c3d4d0')
  tile(b,im,x+10,y+48,'#535763',112);d.text((x+144,y+52),'true 1×',font=font(11,True),fill='#e6dfca')
  tile(b,im,x+144,y+71,'#222731',16);tile(b,im,x+174,y+71,'#dfded2',16)
  d.text((x+144,y+111),'shape 1×',font=font(10),fill='#d0dbd5')
  tile(b,im,x+144,y+129,'#222731',16,True);tile(b,im,x+174,y+129,'#dfded2',16,True)
  d.text((x+10,y+183),'Concept only · no mount',font=font(10),fill='#bdceca')
 b.save(p)
def export(client,index,dest,board_path):
 need(not dest.exists() and not board_path.exists(),'refuse overwrite');rows=roster(index)
 proof={'schema':'origins/regional-tier3-accessory-native-concepts/1','conceptOnly':True,'basicIndexSHA256':INDEX,'stockClientSHA1':CLIENT,'stockReferences':refs(client),'manualSHA256':digest((HERE/'manual.json').read_bytes()),'sameSlotShapeMetrics':metrics(rows),'priorTierSourceSHA256':TIER2_SHA,'priorTierShapeMetrics':tier2_metrics(rows),'modelCodesAssigned':False,'nativeClientVerified':False,'mounted':False,'equippedModelAvailable':False,'items':{}}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for s,im,r in rows:
   id_=s['identityDraft'];raw=png(im);add('Sprites16/'+id_.split(':')[1]+'.png',raw)
   proof['items'][id_]={'label':s['label'],'realm':s['realm'].lower(),'slot':s['slot'],'tier':3,'roleMask':r['roleMask'],'affixGroup':r['affixGroup'],'requiredLevel':7,'physicalForm':s['form'],'candidatePNG_SHA256':digest(raw),'opaquePixels':len(points(im)),'customModelData':None,'approvedForEquip':False}
  add('Manual.json',(HERE/'manual.json').read_bytes());add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(rows,board_path);return proof
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('client','index','dest','board'):p.add_argument(k,type=Path)
 a=p.parse_args();export(a.client,a.index,a.dest,a.board)
