"""Original-only native 16 px Tier III role weapon concepts. No runtime pack."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from pathlib import Path
from io import BytesIO
import json,re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
INDEX_SHA='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
TIER2_SHA='e9f6903c0cf58235ffb7fbfb26d7740fcf55793c71efe295b7e9828b13d7eaea'
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
MASK={'Warrior':1,'Rogue':2,'Hunter':4,'Mage':8,'Priest':16}
PREFIX={'Articuno':'Iceglass','Zapdos':'Thunderhead','Moltres':'Ashen'}
SUFFIX={'Warrior':'Vanguard Hammer','Rogue':'Ranger Blades','Hunter':'Sky Bow','Mage':'Keeper Focus','Priest':'Keeper Chime'}
EXPECTED={realm:{role:prefix+' '+suffix for role,suffix in SUFFIX.items()} for realm,prefix in PREFIX.items()}
REFS=('item/wooden_sword','item/wooden_axe','item/bow','item/mace','item/stick','item/amethyst_shard','item/iron_ingot','item/copper_ingot','item/flint','block/bell_top')
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def png(im):
 o=BytesIO();im.save(o,format='PNG',compress_level=9);return o.getvalue()
def points(im):return {(x,y) for x in range(16) for y in range(16) if im.getpixel((x,y))[3]}
def components(p,diagonal):
 q=set(p);out=[]
 while q:
  seen=[q.pop()]
  for x,y in seen:
   for dx in (-1,0,1):
    for dy in (-1,0,1):
     if not(dx or dy) or (not diagonal and dx and dy):continue
     r=x+dx,y+dy
     if r in q:q.remove(r);seen.append(r)
  out.append(set(seen))
 return out
def paint(s,pal):
 im=Image.new('RGBA',(16,16));seen=set()
 need(all(re.fullmatch('[a-f0-9]{6}',v) for v in pal.values()),'RGB palette')
 for x,y,r in s['runs']:
  need(1<=x and x+len(r)<=15 and 1<=y<=14 and y not in seen and set(r)<=set(pal)|{'.'},'clipped or invalid row '+s['label'])
  seen.add(y)
  for dx,c in enumerate(r):
   if c!='.':im.putpixel((x+dx,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=points(im);n=2 if s['role']=='Rogue' else 1
 need(40<=len(p)<=150 and len(components(p,True))==n,'invalid form '+s['label'])
 need(all(len(c)>=20 for c in components(p,True)),'stray cluster')
 return im
def identity(realm,label):return 'origins_equipment:'+realm.lower()+'/'+label.lower().replace(' ','_')
def roster(index):
 raw=index.read_bytes();need(digest(raw)==INDEX_SHA,'exact basic index');d=json.loads(raw)
 need(d['schema']=='origins/stage33-basic-native-index/1' and d['nativeIssuance'] is False and len(d['rows'])==126,'inactive basic draft')
 rr={r['identity']:r for r in d['rows']};need(len(rr)==126,'duplicate basic identity')
 j=json.loads((HERE/'manual.json').read_text());need(j['conceptOnly'] and len(j['studies'])==15,'concept roster')
 seen=set();out=[]
 for s in j['studies']:
  realm,role=s['realm'],s['role'];label=EXPECTED[realm][role];id_=identity(realm,label)
  need((s['label'],s['identityDraft'])==(label,id_) and (realm,role) not in seen,'concept identity changed')
  r=rr[id_]
  need((r['label'],r['slot'],r['tier'],r['requiredLevel'],r['roleMask'],r['affixGroup'],r['nativeCarrierProposal'])==(label,'weapon',3,7,MASK[role],None,'minecraft:heart_of_the_sea'),'exact role draft mismatch')
  seen.add((realm,role));out.append((s,paint(s,j['palettes'][realm]),r))
 need(len(seen)==15,'exact role draft count')
 return out
def shape_metrics(rows):
 by={(s['realm'],s['role']):(s,im) for s,im,_ in rows}
 need(len(by)==15,'complete Tier III role roster')
 out=[]
 for role in MASK:
  for a,b in combinations(EXPECTED,2):
   sa,ia=by[a,role];sb,ib=by[b,role];p,q=points(ia),points(ib)
   v=max(len(p&r)/len(p|r) for x in range(-3,4) for y in range(-3,4) for r in [{(u+x,v+y) for u,v in q}])
   need(v<1,'identical role silhouette')
   out.append({'role':role,'a':sa['label'],'b':sb['label'],'maximumShiftedJaccard':round(v,6)})
 return out
def tier2_metrics(rows):
 raw=(HERE.parent/'regional-tier2-role-weapon-concepts/manual.json').read_bytes();need(digest(raw)==TIER2_SHA,'exact prior weapon source')
 prior=json.loads(raw);by={(s['realm'],s['role']):s for s in prior['studies']};out=[]
 for s,im,_ in rows:
  q=by[s['realm'],s['role']];old=paint(q,prior['palettes'][q['realm']]);p,qmask=points(im),points(old)
  v=max(len(p&r)/len(p|r) for x in range(-3,4) for y in range(-3,4) for r in [{(a+x,b+y) for a,b in qmask}])
  need(v<1,'identical earlier tier silhouette');out.append({'realm':s['realm'],'role':s['role'],'tier2':q['label'],'tier3':s['label'],'maximumShiftedJaccard':round(v,6)})
 return out
def refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact stock client')
 with ZipFile(client) as z:
  out={}
  for k in REFS:
   raw=z.read('assets/minecraft/textures/'+k+'.png');im=Image.open(BytesIO(raw))
   need(im.width==16 and im.height%16==0 or k=='block/bell_top','stock dimensions')
   out[k]={'sha256':digest(raw),'size':im.size}
 return out
def tile(b,im,x,y,bg,size,shape=False):
 a=im
 if shape:a=Image.new('RGBA',im.size,'#f4ebd3' if bg=='#222731' else '#384147');a.putalpha(im.getchannel('A'))
 if a.size!=(size,size):a=a.resize((size,size),Image.Resampling.NEAREST)
 p=Image.new('RGB',(size+8,size+8),bg);p.paste(a,(4,4),a);b.paste(p,(x,y))
def board(rows,path):
 b=Image.new('RGB',(1340,800),'#27333b');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((24,12),'ORIGINS / Tier III role weapons',font=font(24,True),fill='#f7ecd1')
 d.text((24,48),'15 hand-keyed native 16 × 16 concepts. Exact level 7 inactive weapon roster; no model selector or proof of equip.',font=font(13),fill='#c2d4d3')
 for i,(s,im,_) in enumerate(rows):
  row=i//5;j=i%5;x=24+j*262;y=102+row*232
  if j==0:d.text((24,y-20),s['realm'].upper(),font=font(13,True),fill='#dbe5df')
  d.rectangle((x,y,x+246,y+210),fill='#38474e',outline='#62767e')
  label_font=font(13,True)
  if d.textlength(s['label'],font=label_font)>226:label_font=font(11,True)
  d.text((x+10,y+9),s['label'],font=label_font,fill='#f3e9d1')
  d.text((x+10,y+29),s['role'].upper(),font=font(10),fill='#c3d4d0')
  tile(b,im,x+10,y+48,'#535763',112);d.text((x+144,y+52),'true 1×',font=font(11,True),fill='#e6dfca')
  tile(b,im,x+144,y+71,'#222731',16);tile(b,im,x+174,y+71,'#dfded2',16)
  d.text((x+144,y+111),'shape 1×',font=font(10),fill='#d0dbd5')
  tile(b,im,x+144,y+129,'#222731',16,True);tile(b,im,x+174,y+129,'#dfded2',16,True)
  d.text((x+10,y+183),'Concept only · no mount',font=font(10),fill='#bdceca')
 b.save(path)
def export(client,index,dest,board_path):
 need(not dest.exists() and not board_path.exists(),'refuse overwrite');rows=roster(index)
 proof={'schema':'origins/regional-tier3-role-weapon-native-concepts/1','conceptOnly':True,'basicNativeIndexSHA256':INDEX_SHA,'stockClientSHA1':CLIENT,'stockReferences':refs(client),'manualSHA256':digest((HERE/'manual.json').read_bytes()),'modelCodesAssigned':False,'registeredOrMounted':False,'nativeClientVerified':False,'runtimeOrRecipeChanged':False,'all15SameRoleShapeMetrics':shape_metrics(rows),'priorTierSourceSHA256':TIER2_SHA,'priorTierShapeMetrics':tier2_metrics(rows),'items':{}}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for s,im,r in rows:
   id_=s['identityDraft'];raw=png(im);add('Sprites16/'+id_.split(':')[1]+'.png',raw)
   proof['items'][id_]={'labelDraft':s['label'],'realm':s['realm'].lower(),'slot':'weapon','tierDesign':3,'requiredLevel':7,'roleMaskDraft':r['roleMask'],'physicalForm':s['form'],'nativeArtSize':16,'candidatePNG_SHA256':digest(raw),'opaquePixels':len(points(im)),'components8':len(components(points(im),True)),'customModelData':None,'approvedForEquip':False}
  add('Manual.json',(HERE/'manual.json').read_bytes());add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(rows,board_path);return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('client','index','dest','board'):p.add_argument(k,type=Path)
 a=p.parse_args();export(a.client,a.index,a.dest,a.board)
