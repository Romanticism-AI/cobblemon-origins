"""Fifteen original native16 regional Tier I equipment concepts. No issuer, CMD or active model binding."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from itertools import combinations
from io import BytesIO
from pathlib import Path
import json,re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
INDEX_SHA='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
ROLE_MASK={'Warrior':1,'Rogue':2,'Hunter':4,'Mage':8,'Priest':16}
REALMS={'Frostpine':'articuno','Reedlock':'zapdos','Ashford':'moltres'}
EXPECTED={
 'Frostpine':{'head':('Frostpine Fur Hood',None),'chest':('Frostpine Quilted Vest',None),'feet':('Frostpine Mukluks',None),'ring':('Frostpine Inset Band',None),'weapon':('Frostpine Runewood Staff','Mage')},
 'Reedlock':{'head':('Reedlock Brim Hood',None),'chest':('Reedlock Lamellar Vest',None),'feet':('Reedlock High Boots',None),'ring':('Reedlock Braided Band',None),'weapon':('Reedlock Reedbow','Hunter')},
 'Ashford':{'head':('Ashford Forge Helm',None),'chest':('Ashford Plate Jacket',None),'feet':('Ashford Soot Boots',None),'ring':('Ashford Copper Clasp',None),'weapon':('Ashford Headstone Mace','Warrior')}}
REFS={
 'head':('item/leather_helmet','item/iron_helmet'),
 'chest':('item/leather_chestplate','item/chainmail_chestplate','item/iron_chestplate'),
 'feet':('item/leather_boots','item/iron_boots'),
 'ring':('item/gold_nugget','item/iron_nugget','item/copper_ingot'),
 'weapon':('item/stick','item/amethyst_shard','item/bow','item/mace','item/wooden_axe')}
DECISIONS={
 'head':'Open rim and protective volume; cold thick fur, broad storm brim, square forge guard, respectively.',
 'chest':'Broad torso outline intentionally shared for armor recognition; regional fur collar and padded stitch, horizontal woven lamellae, twin plate/copper closure.',
 'feet':'Two grounded-looking boot icons; low thick insulated boot, long narrow wader and short hard-soled forge boot.',
 'ring':'Actual transparent hole; cold inset oval, horizontal braided band and square thicker clasp.',
 'weapon':'Three distinct class forms, simple Tier I crystal focus, curved taut-string shortbow and compact stone/metal mace.'}
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def png(im):
 o=BytesIO();im.save(o,format='PNG',compress_level=9);return o.getvalue()
def components(points,diagonal=False):
 todo=set(points);out=[];steps=((1,0),(-1,0),(0,1),(0,-1))
 if diagonal:steps+=((1,1),(1,-1),(-1,1),(-1,-1))
 while todo:
  seen={todo.pop()};q=list(seen)
  for x,y in q:
   for dx,dy in steps:
    p=(x+dx,y+dy)
    if p in todo:todo.remove(p);seen.add(p);q.append(p)
  out.append(len(seen))
 return sorted(out,reverse=True)
def points(im):return {(x,y) for x in range(16) for y in range(16) if im.getpixel((x,y))[3]}
def paint(study,pal):
 need(5<=len(pal)<=10 and all(re.fullmatch('[a-f0-9]{6}',v) for v in pal.values()),'native palette')
 im=Image.new('RGBA',(16,16));seen=set()
 for x,y,r in study['runs']:
  need(1<=x and x+len(r)<=15 and 1<=y<=14 and y not in seen and set(r)<=set(pal)|{'.'},'clipped or bad native row '+study['concept'])
  seen.add(y)
  for dx,c in enumerate(r):
   if c!='.':im.putpixel((x+dx,y),tuple(bytes.fromhex(pal[c]))+(255,))
 p=points(im);need(40<=len(p)<=170,'unexpected native opaque count')
 c4=components(p);c8=components(p,True)
 if study['slot']=='feet':
  need(len(c4)==len(c8)==2 and min(c4)>25,'boots must be exactly two complete shoes')
 elif study['concept']=='Reedlock Reedbow':
  need(len(c8)==1 and c4[0]>=65 and all(n==1 for n in c4[1:]),'bow must be continuous with thin diagonal string')
 else:need(len(c4)==1,'single material form disconnected')
 if study['slot']=='ring':
  transparent={(x,y) for y in range(16) for x in range(16)}-p
  # Count genuine enclosed aperture by flooding outside using orthogonal steps.
  outside={(0,0)};todo=list(outside)
  for x,y in todo:
   for z in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
    if z in transparent and z not in outside:outside.add(z);todo.append(z)
  need(len(transparent-outside)>=8,'ring has no genuine open inner aperture')
 return im,c4,c8
def roster():
 doc=json.loads((HERE/'manual.json').read_text())
 need(doc['conceptOnly'] and doc['noReservedIds'] and doc['nativeSize']==16 and set(doc['palettes'])==set(REALMS),'concept-only exact source')
 seen=set();out=[]
 for s in doc['studies']:
  region=s['realm'];slot=s['slot'];name,role=EXPECTED[region][slot];key=(region,slot)
  need(key not in seen and (s['concept'],s['role'],s['worldRealm'])==(name,role,REALMS[region]),'concept identity drift')
  identity='origins_equipment:'+REALMS[region]+'/'+name.lower().replace(' ','_')
  need(s['identityDraft']==identity and 'cmd' not in s,'concept namespace only')
  seen.add(key);im,c4,c8=paint(s,doc['palettes'][region]);out.append((s,im,c4,c8))
 need(len(seen)==15 and seen=={(r,k) for r,d in EXPECTED.items() for k in d},'missing regional slot concept')
 return out
def index_witness(index,studies):
    raw=index.read_bytes()
    need(digest(raw)==INDEX_SHA,'exact current basic native identity index')
    data=json.loads(raw)
    need(data['schema']=='origins/stage33-basic-native-index/1' and data['nativeIssuance'] is False and len(data['rows'])==126,'inactive complete basic identity table')
    by={r['identity']:r for r in data['rows']};need(len(by)==126,'unique basic draft identities')
    bindings={}
    for s,_,_,_ in studies:
        key=s['identityDraft'];r=by[key]
        need((r['label'],r['slot'],r['tier'],r['requiredLevel'],r['roleMask'])==
            (s['concept'],s['slot'],1,1,ROLE_MASK[s['role']] if s['role'] else 31),'basic proposed art identity differs')
        need(r['affixGroup']==('ring_offense' if s['slot']=='ring' else None),'ring draft slot mismatch')
        bindings[key]={'carrierProposal':r['nativeCarrierProposal'],'roleMask':r['roleMask'],'affixGroup':r['affixGroup']}
    return bindings
def stock_refs(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact stock Java 1.21.1 client')
 with ZipFile(client) as z:
  out={}
  for key in sorted({x for y in REFS.values() for x in y}):
   raw=z.read('assets/minecraft/textures/'+key+'.png');im=Image.open(BytesIO(raw));need(im.width==16 and im.height%16==0,'stock asset native width')
   out[key]=digest(raw)
 return out
def overlap(a,b):
 p,q=points(a),points(b);return max(len(p&r)/len(p|r) for x in range(-3,4) for y in range(-3,4) for r in [{(u+x,v+y) for u,v in q}])
def shape_metrics(studies):
 rows=[];by={(s['realm'],s['slot']):im for s,im,_,_ in studies}
 for slot in EXPECTED['Frostpine']:
  for a,b in combinations(REALMS,2):
   iou=overlap(by[a,slot],by[b,slot]);need(iou<1,'generic identical opaque silhouettes: '+slot)
   rows.append({'slot':slot,'a':a,'b':b,'maximumShiftedJaccard':round(iou,6)})
 return rows
def tile(out,im,x,y,bg,size,shape=False):
 a=im
 if shape:
  a=Image.new('RGBA',im.size,'#f4ebd3' if bg=='#222731' else '#384147');a.putalpha(im.getchannel('A'))
 if a.size!=(size,size):a=a.resize((size,size),Image.Resampling.NEAREST)
 p=Image.new('RGB',(size+8,size+8),bg);p.paste(a,(4,4),a);out.paste(p,(x,y))
def board(studies,path):
 b=Image.new('RGB',(1260,800),'#27333b');d=ImageDraw.Draw(b)
 font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
 d.text((24,12),'ORIGINS / Tier I regional equipment concepts',font=font(24,True),fill='#f7ecd1')
 d.text((24,48),'Original native 16 × 16 pixel art. Canonical realm draft IDs only. No CMD, game model, recipe or equip approval.',font=font(13),fill='#c2d4d3')
 labels={'Frostpine':'ARTICUNO · COLDWOOD / FUR','Reedlock':'ZAPDOS · REED / WEATHER CLOTH','Ashford':'MOLTRES · FORGE / SOOT LEATHER'}
 colors={'Frostpine':'#b6dbe1','Reedlock':'#bdd5b0','Ashford':'#e1b18d'}
 for i,(s,im,_,_) in enumerate(studies):
  row=i//5;j=i%5;x=24+j*244;y=102+row*232
  if j==0:d.text((24,y-20),labels[s['realm']],font=font(13,True),fill=colors[s['realm']])
  d.rectangle((x,y,x+225,y+210),fill='#38474e',outline='#62767e')
  d.text((x+10,y+9),s['concept'],font=font(14,True),fill='#f3e9d1')
  d.text((x+10,y+29),s['slot'].upper()+(' · '+s['role'] if s['role'] else ''),font=font(10),fill='#c3d4d0')
  tile(b,im,x+10,y+48,'#535763',112)
  d.text((x+144,y+52),'true 1×',font=font(11,True),fill='#e6dfca')
  tile(b,im,x+144,y+71,'#222731',16);tile(b,im,x+174,y+71,'#dfded2',16)
  d.text((x+144,y+111),'shape 1×',font=font(10),fill='#d0dbd5')
  tile(b,im,x+144,y+129,'#222731',16,True);tile(b,im,x+174,y+129,'#dfded2',16,True)
  d.text((x+10,y+183),'Visual concept, no mount.',font=font(10),fill='#bdceca')
 b.save(path)
def export(client,index,dest,board_path):
 need(not dest.exists() and not board_path.exists(),'refuse overwrite')
 rows=roster();bound=index_witness(index,rows);stock=stock_refs(client);shapes=shape_metrics(rows)
 proof={'schema':'origins/regional-tier1-native-inventory-concepts/1','conceptOnly':True,'identityDraftOnly':True,'modelCodesAssigned':False,
  'stockClientSHA1':CLIENT,'stockReferenceSHA256':stock,'draftNativeIndexSHA256':INDEX_SHA,'manualSHA256':digest((HERE/'manual.json').read_bytes()),'items':{},
  'sameSlotMaskComparisons':shapes,'realmCounts':{r:5 for r in REALMS.values()},'roleWeapons':['Mage','Hunter','Warrior'],
  'nativeClientVerified':False,'registeredOrMounted':False,'runtimeOrRecipeChanged':False}
 with ZipFile(dest,'x') as z:
  def add(n,raw):
   e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
  for s,im,c4,c8 in rows:
   identity=s['identityDraft'];name=identity.split(':')[1];raw=png(im);add('Sprites16/'+name+'.png',raw)
   proof['items'][identity]={'labelDraft':s['concept'],'realm':s['worldRealm'],'slot':s['slot'],'tierDesign':1,'roleDraft':s['role'],
      'nativeArtSize':16,'candidatePNG_SHA256':digest(raw),'opaquePixels':len(points(im)),'fourNeighborComponents':c4,'eightNeighborComponents':c8,
      'physicalForm':s['form'],'designPrinciple':DECISIONS[s['slot']],'draftNativeCarrierProposal':bound[identity],'customModelData':None,'approvedForEquip':False}
  add('Manual.json',(HERE/'manual.json').read_bytes());add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 board(rows,board_path);return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('client',type=Path);p.add_argument('index',type=Path);p.add_argument('dest',type=Path);p.add_argument('board',type=Path)
 a=p.parse_args();export(a.client,a.index,a.dest,a.board)
