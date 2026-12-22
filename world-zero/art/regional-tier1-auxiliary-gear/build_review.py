"""15 Tier1 supplementary regional armor/accessory/shield concept sprites, no selectors."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from pathlib import Path
from io import BytesIO
import json,sys,re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
INDEX_SHA='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
FIRST_KIT_SHA='66bd1d35dd8699b6c61e78f06909cda236954c8635b8f4cb7546505962437860'
REGIONAL_PREFIX={'Articuno':'Frostpine','Zapdos':'Reedlock','Moltres':'Ashford'}
EXPECTED={
 'Articuno':{'legs':'Frostpine Wool Trousers','necklace':'Frostpine Pinebone Pendant','ring':'Frostpine Hearth Ring','relic':'Frostpine Winter Charm','shield':'Frostpine Timber Buckler'},
 'Zapdos':{'legs':'Reedlock Reed Legwraps','necklace':'Reedlock River Cord','ring':'Reedlock Storm Ring','relic':'Reedlock Stormreed Talisman','shield':'Reedlock Reed Buckler'},
 'Moltres':{'legs':'Ashford Tuff Legguards','necklace':'Ashford Cinder Pendant','ring':'Ashford Ashguard Band','relic':'Ashford Coalheart Charm','shield':'Ashford Forge Buckler'}}
REFS=('item/leather_leggings','item/iron_leggings','item/chainmail_leggings','item/bone','item/string','item/lead','item/copper_ingot','item/iron_ingot','item/charcoal','item/amethyst_shard','entity/shield_base')
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def png(im):
 o=BytesIO();im.save(o,format='PNG',compress_level=9);return o.getvalue()
def points(im):return {(x,y) for x in range(16) for y in range(16) if im.getpixel((x,y))[3]}
def flood(points,start):
 seen={start};q=list(seen)
 for x,y in q:
  for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if p in points and p not in seen:seen.add(p);q.append(p)
 return seen
def paint(s,pal):
 need(all(re.fullmatch('[a-f0-9]{6}',v) for v in pal.values()),'exact RGB palette')
 im=Image.new('RGBA',(16,16));seen=set()
 for x,y,r in s['runs']:
  need(1<=x and x+len(r)<=15 and 1<=y<=14 and y not in seen and set(r)<=set(pal)|{'.'},'clipped or invalid row '+s['label'])
  seen.add(y)
  for dx,c in enumerate(r):
   if c!='.':im.putpixel((x+dx,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=points(im);need(40<=len(p)<=170 and flood(p,next(iter(p)))==p,'disconnected or bad opacity '+s['label'])
 if s['slot']=='ring':
  t={(x,y) for x in range(16) for y in range(16)}-p
  need(len(t-flood(t,(0,0)))>=8,'defense ring missing real aperture')
 return im
def roster(index):
 raw=index.read_bytes();need(digest(raw)==INDEX_SHA,'exact basic index')
 d=json.loads(raw);need(d['schema']=='origins/stage33-basic-native-index/1' and d['nativeIssuance'] is False and len(d['rows'])==126,'inactive complete basic draft')
 rr={r['identity']:r for r in d['rows']};need(len(rr)==126,'duplicate basic identity')
 j=json.loads((HERE/'manual.json').read_text());need(j['conceptOnly'] and len(j['studies'])==15,'exact concept roster')
 seen=set();out=[]
 for s in j['studies']:
  realm,slot=s['realm'],s['slot'];label=EXPECTED[realm][slot];identity='origins_equipment:'+realm.lower()+'/'+label.lower().replace(' ','_')
  need((s['label'],s['identityDraft'])==(label,identity) and (realm,slot) not in seen,'concept identity changed')
  row=rr[identity]
  need((row['label'],row['slot'],row['tier'],row['requiredLevel'],row['roleMask'])==(label,slot,1,1,1 if slot=='shield' else 31),
    'exact basic native draft identity')
  need(row['affixGroup']==('ring_defense' if slot=='ring' else None),'defense ring mismatch')
  seen.add((realm,slot));out.append((s,paint(s,j['palettes'][realm]),row))
 need(len(seen)==15,'exact unique supplemental set')
 return out
def refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact stock client')
 with ZipFile(client) as z:
  out={}
  for k in REFS:
   raw=z.read('assets/minecraft/textures/'+k+'.png');im=Image.open(BytesIO(raw))
   # Shield is a native geometry skin, not an item sprite. Do not label it as a flat comparator.
   need(im.width==16 and im.height%16==0 or k=='entity/shield_base' and im.size==(64,64),'stock reference dimensions')
   out[k]=digest(raw)
 return out
def overlap(a,b):
 p,q=points(a),points(b);return max(len(p&r)/len(p|r) for x in range(-3,4) for y in range(-3,4) for r in [{(u+x,v+y) for u,v in q}])
def metrics(rows):
 by={(s['realm'],s['slot']):im for s,im,_ in rows};out=[]
 for k in EXPECTED['Articuno']:
  for a,b in combinations(EXPECTED,2):
   v=overlap(by[a,k],by[b,k]);need(v<1,'identical same-slot mask')
   out.append({'slot':k,'a':a,'b':b,'maximumShiftedJaccard':round(v,6)})
 return out
def offense_ring_metrics(rows):
    source=HERE.parent/'regional-tier1-gear-concepts/manual.json'
    raw=source.read_bytes();need(digest(raw)==FIRST_KIT_SHA,'exact existing offense ring visual concepts')
    kit=json.loads(raw);by={s['worldRealm']:s for s in kit['studies'] if s['slot']=='ring'}
    out=[]
    for s,im,_ in rows:
        if s['slot']!='ring':continue
        old=by[s['realm'].lower()];pal=kit['palettes'][REGIONAL_PREFIX[s['realm']]]
        prev=Image.new('RGBA',(16,16))
        for x,y,run in old['runs']:
            for i,c in enumerate(run):
                if c!='.':prev.putpixel((x+i,y),tuple(bytes.fromhex(pal[c]))+(255,))
        v=overlap(prev,im);need(v<.80,'defense ring silhouette too close to offense draft')
        out.append({'realm':s['realm'],'offenseIdentityDraft':old['identityDraft'],'defenseIdentityDraft':s['identityDraft'],'maximumShiftedJaccard':round(v,6)})
    need(len(out)==3,'exact region ring pairs')
    return out
def tile(out,im,x,y,bg,size,shape=False):
 a=im
 if shape:
  a=Image.new('RGBA',im.size,'#f4ebd3' if bg=='#222731' else '#384147');a.putalpha(im.getchannel('A'))
 if a.size!=(size,size):a=a.resize((size,size),Image.Resampling.NEAREST)
 p=Image.new('RGB',(size+8,size+8),bg);p.paste(a,(4,4),a);out.paste(p,(x,y))
def board(rows,path):
 b=Image.new('RGB',(1260,800),'#27333b');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((24,12),'ORIGINS / Tier I auxiliary equipment concepts',font=font(24,True),fill='#f7ecd1')
 d.text((24,48),'15 original native 16 × 16 pixel arts. Defense rings, relics, necklaces, leggings and bucklers. No CMD or native equip.',font=font(13),fill='#c2d4d3')
 colors={'Articuno':'#b6dbe1','Zapdos':'#bdd5b0','Moltres':'#e1b18d'}
 for i,(s,im,_) in enumerate(rows):
  row=i//5;j=i%5;x=24+j*244;y=102+row*232
  if j==0:d.text((24,y-20),s['realm'].upper(),font=font(13,True),fill=colors[s['realm']])
  d.rectangle((x,y,x+225,y+210),fill='#38474e',outline='#62767e')
  d.text((x+10,y+9),s['label'],font=font(13,True),fill='#f3e9d1')
  d.text((x+10,y+29),s['slot'].upper()+(' · DEFENSE' if s['slot']=='ring' else ' · WARRIOR' if s['slot']=='shield' else ''),font=font(10),fill='#c3d4d0')
  tile(b,im,x+10,y+48,'#535763',112);d.text((x+144,y+52),'true 1×',font=font(11,True),fill='#e6dfca')
  tile(b,im,x+144,y+71,'#222731',16);tile(b,im,x+174,y+71,'#dfded2',16)
  d.text((x+144,y+111),'shape 1×',font=font(10),fill='#d0dbd5')
  tile(b,im,x+144,y+129,'#222731',16,True);tile(b,im,x+174,y+129,'#dfded2',16,True)
  d.text((x+10,y+183),'Visual concept, no mount.',font=font(10),fill='#bdceca')
 b.save(path)
def export(client,index,dest,board_path):
 need(not dest.exists() and not board_path.exists(),'refuse overwrite')
 rows=roster(index);stock=refs(client);shape=metrics(rows);ring_masks=offense_ring_metrics(rows)
 proof={'schema':'origins/regional-tier1-auxiliary-native-concepts/1','conceptOnly':True,'basicNativeIndexSHA256':INDEX_SHA,
  'stockClientSHA1':CLIENT,'stockReferenceSHA256':stock,'manualSHA256':digest((HERE/'manual.json').read_bytes()),
  'modelCodesAssigned':False,'registeredOrMounted':False,'nativeClientVerified':False,'runtimeOrRecipeChanged':False,'sameSlotShapeMetrics':shape,'firstTier1KitSourceSHA256':FIRST_KIT_SHA,'offenseDefenseRingShapeMetrics':ring_masks,'items':{}}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for s,im,row in rows:
   id_=s['identityDraft'];raw=png(im);add('Sprites16/'+id_.split(':')[1]+'.png',raw)
   proof['items'][id_]={'labelDraft':s['label'],'realm':s['realm'].lower(),'slot':s['slot'],'tierDesign':1,'roleMaskDraft':row['roleMask'],
    'affixGroup':row['affixGroup'],'nativeCarrierProposal':row['nativeCarrierProposal'],'physicalForm':s['form'],'nativeArtSize':16,
    'candidatePNG_SHA256':digest(raw),'opaquePixels':len(points(im)),'customModelData':None,'approvedForEquip':False}
  add('Manual.json',(HERE/'manual.json').read_bytes());add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(rows,board_path);return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('client','index','dest','board'):p.add_argument(k,type=Path)
 a=p.parse_args();export(a.client,a.index,a.dest,a.board)
