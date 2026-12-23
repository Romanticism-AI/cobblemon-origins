"""Native top-state delta e549 and exact equal-capacity all-level review.
Original 72 and both earlier review layers unchanged, no live spawn claims."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from base64 import b64decode
from io import BytesIO
from hashlib import sha256
from collections import Counter
import json,numpy as np
from PIL import Image
import macro_landmass_atlas as m
from latest_three_realm_terrain_atlas import top,records
W=Path(__file__).resolve().parents[1]
BASE='6fbab68abeb91fe54809a6557b5775f3df2051f19f3f0c36968c8d03c9ae5deb'
PRE='f25c35e3a352ef0ad64f97a2e0e7c4703b06da8f0d2e56dd562efa2349ed9fcb'
AFTER='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
REVIEW='6e01c5496c6e3a82ae7d857aef79854690fc7af4043b9c1ed558c78d9b759237'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
def h(p):return sha256(p.read_bytes()).hexdigest()
def need(v,msg):
 if not v:raise ValueError(msg)
def replace(s,a,b):
 need(s.count(a)==1,'changed exact atlas template '+a[:50]);return s.replace(a,b)
def build(base,before,after,review,catalog,client,out):
 for p,expected in ((base,BASE),(before,PRE),(after,AFTER),(review,REVIEW),(catalog,CAT),(client,CLIENT)):need(h(p)==expected,'wrong exact native atlas source '+str(p))
 txt=base.read_text();prefix,tail=txt.split('const DATA=',1);raw,js=tail.split(';\nconst Q=',1);data=json.loads(raw);doc=json.loads(review.read_text())
 need(data['sources']['new']==PRE and doc['allRealmLevels1To10ReviewCovered'] and doc['reviewSeatCount']==51 and not doc['nativePopulationActivated'] and not doc['signedPopulationPolicyChanged'],'review scope changed')
 # Exact changed raw packet state only, no procedural terrain.
 delta={};changed_regions=0;packets=0
 with ZipFile(before) as a,ZipFile(after) as b:
  ma=json.loads(a.read('geometry-receipt.json'));mb=json.loads(b.read('geometry-receipt.json'))
  need(set(ma['regions'])==set(mb['regions']),'region set changed')
  for name in sorted(ma['regions']):
   if ma['regions'][name]['sha256']==mb['regions'][name]['sha256']:continue
   changed_regions+=1;ar,br=records(a.read(name)),records(b.read(name));need(ar.keys()==br.keys(),'unexpected chunk addition/loss')
   rx,rz=map(int,name[9:-4].split('.'))
   for i in sorted(ar):
    if ar[i]==br[i]:continue
    packets+=1;p,q=top(ar[i]),top(br[i]);need(p.keys()==q.keys(),'unexpected top column deletion')
    x0,z0=(rx*32+i%32)*16,(rz*32+i//32)*16
    for (x,z),state in q.items():
     if p[(x,z)]!=state:delta[x0+x,z0+z]=(p[(x,z)],state)
  need(mb['source_water']==2283 and mb['terrain_chunks']==52822 and mb['dry_blocks']==155745857,'native after census drift')
  materials={state[1]['Name'] for _,state in delta.values()};saved_top,saved_tint=m.textures.TOP_NAMES,m.textures.TINT
  try:
   m.textures.TOP_NAMES={**saved_top,'water':'water_still','grass_block':'grass_block_top','podzol':'podzol_top','spruce_log':'spruce_log_top'}
   m.textures.TINT={**saved_tint,'water':(.25,.58,.90),'spruce_leaves':(.46,.60,.43),'oak_leaves':(.54,.69,.37)}
   colors=m.atlas.palette(client,materials)
  finally:m.textures.TOP_NAMES=saved_top;m.textures.TINT=saved_tint
  tiles={tuple(t['tile']):t for t in data['tiles']};images={};cache={}
  for t in tiles.values():
   if t.get('old')=='new':t['old']=t['new']
  def actual(x,z):
   cx,cz=x//16,z//16;key=cx,cz
   if key not in cache:
    name=f'region/r.{cx//32}.{cz//32}.mca'
    packet=records(b.read(name)).get(cx%32+32*(cz%32)) if name in mb['regions'] else None
    cache[key]=top(packet) if packet else {}
   return cache[key].get((x%16,z%16))
  for (x,z),(_,now) in delta.items():
   key=x//512*512,z//512*512;need(key in tiles,'exact atlas tile absent')
   if key not in images:images[key]=np.array(Image.open(BytesIO(b64decode(tiles[key]['new']))).convert('RGBA'))
   mat=images[key];px,pz=x-key[0],z-key[1];need(mat[pz,px,3]==255,'actual old top pixel absent');Y,state=now
   neighbor=lambda X,Z:(actual(X,Z) or (Y,None))[0]
   gx=(neighbor(x+1,z)-neighbor(x-1,z))*.5;gz=(neighbor(x,z+1)-neighbor(x,z-1))*.5
   shade=max(.57,min(1.25,.93+(-gx-gz)*.055));mat[pz,px,:3]=np.clip(np.rint(np.array(colors[state['Name']])*shade),0,255)
  for key,a in images.items():tiles[key]['new']=m.png(a)
 existing={r['slot']:r for r in data['access'] if r.get('slot')}
 existing.update({r['slot']:r for r in data['balancedEcologyReview']['ground']})
 existing.update({r['slot']:r for r in data['balancedEcologyReview']['conditional']})
 species={r['id']:r for r in json.loads(catalog.read_text())['registry']}
 outrows=[]
 for r in doc['selectedSeats']:
  slot,realm,root=r['physicalSeat'],r['realm'],r['family'];face=species[root];kind=r['kind'];need(realm in face['realms'] and r['role']==face['class'] and not r['nativeActivation'],'canonical review role/realm drift')
  if 'HOVER' in kind:
   e=json.loads((W/'qa/evidence'/r['source']).read_text());v=e.get('row') or e['rows'][0];need(v['family']==root and v['realm']==realm and not v['runtimeActivated'],'wrong actual hover proof')
   feet,bed=v['observerFeet'],v['start'];status='review_flight'
  elif 'WATER_REVIEW' in kind:
   e=json.loads((W/'qa/evidence'/r['source']).read_text())['site']['actualWetHabitat'];need(e['mutuallyExclusiveSeat'] and not e['nativeSpawnApproved'],'wet seat authority drift');feet,bed=e['actualDryObserverFeet'],e['actualDryLandingFeet'];status='review_wet'
  else:
   p=existing[slot];feet,bed=p['feet'],p.get('bed',p['feet']);status='review_flight' if 'FLIGHT' in kind else 'review_conditional' if 'CONDITIONAL' in kind else 'review_ground'
  label=r['site'] if ' ' in r['site'] and '/' not in r['site'] else r['canonicalDistrict']+' · '+face['species']
  detail=f"{face['species']} ({root}) · {r['role']} · Lv {r['level']} · {r['canonicalDistrict']}. "+{'review_flight':'Actual stock movement fixture passed; native world admission still pending.','review_wet':'One mutually exclusive wet habitat; native swimming/capture still pending.','review_conditional':'Separate physical candidate; independent admission still pending.','review_ground':'Ground-compatible physical seat; independent admission still pending.'}[status]
  if r.get('alternativeSameSeat'):detail+=' Alternate: '+species[r['alternativeSameSeat']['family']]['species']+' (same seat, never simultaneous).'
  if r.get('singleNormalEntrance'):detail+=' Single historical entrance; no second independent exit.'
  detail+=' Not active; no rates or population repin.'
  outrows.append(dict(name=label,species=face['species'],realm=realm.lower(),category='hunt_candidate',reviewKind='levels',candidateStatus=status,level=r['level'],slot=slot,feet=feet,bed=bed,milestone=r['milestoneFloor'],detail=detail,newOnly=True,role=r['role'],steps=r['baselineHomeSteps']))
 need(len(outrows)==len({p['slot'] for p in outrows})==51 and Counter(p['realm'] for p in outrows)=={'articuno':17,'moltres':17,'zapdos':17} and all({p['level'] for p in outrows if p['realm']==r}==set(range(1,11)) for r in ('articuno','moltres','zapdos')),'all-level review allocation drift')
 data['balancedEcologyReview']['levels']=outrows;data['balancedEcologyReview']['levelsSourceSha256']=REVIEW;data['balancedEcologyReview']['levelsGeometry']=AFTER
 data['sources']['new']=AFTER;data['geometrySourceWater']=2283;data['lastNativeRouteDelta']={'changedTopColumns':len(delta),'newNativeColumns':0,'changedRegions':changed_regions,'changedNativePackets':packets}
 js=replace(js,'DATA.balancedEcologyReview.ground,DATA.balancedEcologyReview.conditional);','DATA.balancedEcologyReview.ground,DATA.balancedEcologyReview.conditional,DATA.balancedEcologyReview.levels);')
 js=replace(js,"['conditional','Conditional roles']","['conditional','Conditional roles'],['levels','All-level review']")
 js=replace(js,"if(p.candidateStatus==='review_conditional')return '#bda6fa';","if(p.candidateStatus==='review_flight')return '#f8c466';if(p.candidateStatus==='review_wet')return '#52b6ff';if(p.candidateStatus==='review_conditional')return '#bda6fa';")
 js=replace(js,"(p.candidateStatus==='review_conditional'?'CONDITIONAL OFF':'GROUND REVIEW OFF')","(p.candidateStatus==='review_flight'?'FLIGHT REVIEW OFF':p.candidateStatus==='review_wet'?'WET REVIEW OFF':p.candidateStatus==='review_conditional'?'CONDITIONAL OFF':'GROUND REVIEW OFF')")
 js=replace(js,"+' · OFF; not runtime')","+(ecologyMode==='levels'?' · Lv1–10 per realm':'')+' · OFF; not runtime')")
 out.write_text(prefix+'const DATA='+json.dumps(data,separators=(',',':')).replace('</','<\\/')+';\nconst Q='+js)
 return {'allLevelsNativeGeometry':AFTER,'nativeChangedTopColumns':len(delta),'changedRegions':changed_regions,'changedPackets':packets,'nativeActiveBeds':0,'threeRealm51ReviewSeats':True,'allLevels1to10':True,'htmlSha256':h(out)}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','before','after','review','catalog','client','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
