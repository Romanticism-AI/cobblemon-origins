"""Native carrier routing, exact historical selected art hashes, no mount/issuance."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from collections import Counter,defaultdict
import json
from PIL import Image
HERE=Path(__file__).resolve().parent;ART=HERE.parent;W=ART.parent
INDEX='7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176';CHOICES='67173f6b916e718f167a89cae710507053d60e41124f5275122df3cfe62d1023';EVIDENCE='dfe8694a7358f9040a52c9069f97d3f5835d993f9493808dd48c09e465e2e047';CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88';BASIC='c7f274938fd3aa415310aa92d66f08516b3349ccaf2adbefde101f792770e4c8'
NS='origins_signature_design';ROOT='assets/'+NS+'/';BASE='assets/minecraft/models/item/';MANIFEST='origins-stage33-signature-native-review.json'
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(raw):return sha256(raw).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def png(im):
 b=BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def route(rows,code,block,default):
 result=default
 for row in rows:
  if all((code if k=='custom_model_data' else block if k=='blocking' else 0)>=v for k,v in row['predicate'].items()):result=row['model']
 return result

def raised(model,stock,block):
 result={**model,'display':{k:dict(v) for k,v in model['display'].items()}}
 for view in ('thirdperson_righthand','thirdperson_lefthand','firstperson_righthand','firstperson_lefthand'):
  a=stock['display'][view];b=block['display'][view];pose=result['display'][view]
  pose['rotation']=[round((x+y-z+180)%360-180,3) for x,y,z in zip(pose['rotation'],b['rotation'],a['rotation'])]
  pose['translation']=[round(max(-16,min(16,x+(y-z)*.55)),3) for x,y,z in zip(pose['translation'],b['translation'],a['translation'])]
 return result

def build(index,client,sources,out,basic=None):
 raw=index.read_bytes();c=(ART/'stage33_signature_pack_review/choices.json').read_bytes();e=(W/'qa/evidence/Stage33-Signature-Item-Display-Review-Offline.json').read_bytes();need(sha(raw)==INDEX and sha(c)==CHOICES and sha(e)==EVIDENCE and sha1(client.read_bytes()).hexdigest()==CLIENT,'exact authority and source review pins')
 idx=json.loads(raw);old=json.loads(e);choice=json.loads(c);need(not idx['nativeIssuance'] and choice['reviewOnly'] and old['reviewOnly'] and not old['mountAuthorized'],'closed authority')
 ix={r['identity']:r for r in idx['rows']};wr={r['identity']:r for r in old['items']};choices={r['identity']:r for r in choice['items']};need(len(ix)==len(wr)==len(choices)==106 and set(ix)==set(wr)==set(choices),'exact roster')
 sr=json.loads((sources/'Sources.json').read_text());by={s['candidate']:s for s in sr};need(len(by)==len(sr)==189,'exact reconstructed named source inventory')
 assets={};carriers=defaultdict(list);records=[];selected=[];stock=ZipFile(client);shield=json.loads(stock.read(BASE+'shield.json'));blocking=json.loads(stock.read(BASE+'shield_blocking.json'))
 def icon(candidate,exact,prior,current):
  row=by[candidate];need(row['identity']==current['identity'] and row['label']==current['label'],'named art source');need(row['sourceFiles']==prior,'exact original source files')
  for k,h in row['sourceFiles'].items():need(sha((ART/k).read_bytes())==h,'source file changed '+k)
  raw=(sources/candidate/'icon.png').read_bytes();im=Image.open(BytesIO(raw)).convert('RGBA');need(sha(raw)==row['iconPNG'] and sha(im.tobytes())==row['iconRGBA']==exact and im.width==im.height and im.width in (16,32),'exact old icon bytes');return raw,im.width
 for id_,row in sorted(ix.items()):
  p=wr[id_];c=choices[id_];need(row['label']==p['label']==c['label'] and row['model']==p['modelReservation'] and row['slot']==p['designSlot'] and c['mode']==p['mode'],'exact title/slot/reservation '+id_)
  entry={'identity':id_,'label':row['label'],'carrier':row['carrier'],'code':row['model'],'mode':p['mode'],'historicalDetachedEligible':row['detachedEligible'],'selected':False,'approvedForIssue':False}
  if p['mode'] in ('hold','unallocated'):
   need(not p['selectedInOptionalArchive'],'unbound historical hold');records.append(entry);continue
  iconraw,n=icon(c['inventoryCandidate'],p['inventoryRGBA'],p['inventorySourceFiles'],row);need(sha(iconraw)==p['inventoryPNG'],'exact old inventory PNG')
  ref=p['prospectiveModel'];tail=ref.split(':')[1];path=ROOT+'models/'+tail+'.json';stem=ROOT+'textures/'+tail
  if c['mode']=='flat':
   model={'parent':'minecraft:item/generated','textures':{'layer0':ref}};texture=stem+'.png';assets[texture]=iconraw;iconpath=texture
  else:
   art=by[c['candidate']];need(art['identity']==id_ and art['sourceFiles']==p['geometrySourceFiles'],'exact original geometry source')
   for k,h in art['sourceFiles'].items():need(sha((ART/k).read_bytes())==h,'geometry source file changed '+k)
   target=sources/c['candidate']/c['model'];original=(target/'model.json').read_bytes();tex=(target/'atlas.png').read_bytes();need(sha(original)==p['priorExactModelSHA256']==c['modelSHA256'] and sha(tex)==p['atlasPNG']==c['atlasSHA256'],'exact historical model/atlas bytes')
   model=json.loads(original);need(len(model['elements'])==p['cuboids'] and 'overrides' not in model,'expected historical cuboids');model['textures']={k:ref+'_atlas' for k in model['textures']};texture=stem+'_atlas.png';assets[texture]=tex;iconpath=stem+'_inventory.png';assets[iconpath]=iconraw
  need(sha(enc(model))==p['candidateModelSHA256'],'exact historical normalized model '+id_)
  untinted=c['mode']=='flat' and row['carrier'].startswith('minecraft:leather_')
  if untinted:
   blank=ROOT+'textures/item/transparent_armor_'+str(n)+'.png';assets.setdefault(blank,png(Image.new('RGBA',(n,n))))
   model={'parent':'minecraft:item/generated','textures':{'layer0':NS+':item/transparent_armor_'+str(n),'layer1':ref,'particle':ref}}
  assets[path]=enc(model);blockref=None;blockpath=None
  if row['carrier']=='minecraft:shield':
   if c['mode']=='model':
    br=raised(model,shield,blocking);need(br['elements']==model['elements'] and br['textures']==model['textures'] and br['display']!=model['display'],'exact inherited shield geometry');blockref=ref+'_blocking';blockpath=ROOT+'models/'+tail+'_blocking.json';assets[blockpath]=enc(br)
   else:blockref='item/shield_blocking' # flat historical icon never fabricates raised geometry
  entry.update(selected=True,model=ref,modelFile=path,modelSHA256=sha(assets[path]),historicalModelSHA256=p['candidateModelSHA256'],textureFile=texture,textureSHA256=sha(assets[texture]),iconFile=iconpath,iconSHA256=sha(iconraw),iconRGBA=p['inventoryRGBA'],iconSize=n,cuboids=p['cuboids'],untintedLeatherIcon=untinted,blockingModel=blockref,blockingFile=blockpath,blockingSHA256=sha(assets[blockpath]) if blockpath else None)
  selected.append(entry);records.append(entry);carriers[row['carrier'].split(':')[1]].append(entry)
 need(len(selected)==97 and Counter(x['mode']for x in records)=={'model':42,'flat':55,'hold':5,'unallocated':4} and len(carriers)==6,'exact selected roster')
 carrierReceipts={};stockBases=set(BASE+x+'.json' for x in carriers);basicRows=[]
 if basic is not None:
  need(sha(basic.read_bytes())==BASIC,'exact untinted all126 basic archive');bz=ZipFile(basic);bv=json.loads(bz.read('origins-basic-all-preview.json'));basicRows=bv['items'];need(len(basicRows)==126,'exact basic 126 routes')
  for n in bz.namelist():
   if n in stockBases or n=='pack.mcmeta':continue
   need(n not in assets,'basic/signature asset collision');assets[n]=bz.read(n)
 for carrier,group in sorted(carriers.items()):
  path=BASE+carrier+'.json';original=stock.read(path);model=json.loads(original);stockOverrides=model.pop('overrides',[]);fb=ROOT+'models/item/fallback/'+carrier+'.json';fref=NS+':item/fallback/'+carrier;assets[fb]=enc(model);overrides=list(stockOverrides)
  for entry in sorted(group,key=lambda x:x['code']):
   code=entry['code'];need(code is not None,'no unallocated selector');overrides.append({'predicate':{'custom_model_data':code},'model':entry['model']})
   if entry['blockingModel']:overrides.append({'predicate':{'custom_model_data':code,'blocking':1},'model':entry['blockingModel']})
   overrides.append({'predicate':{'custom_model_data':code+1},'model':fref})
   for old in stockOverrides:overrides.append({'predicate':{'custom_model_data':code+1,**old['predicate']},'model':old['model']})
  if basic is not None:
   baseModel=json.loads(bz.read(path));baseOverrides=baseModel.pop('overrides',[]);need(baseModel==model and baseOverrides[:len(stockOverrides)]==stockOverrides,'basic exact stock baseline');addition=baseOverrides[len(stockOverrides):];need(min(o['predicate']['custom_model_data'] for o in addition)>max(o['predicate']['custom_model_data'] for o in overrides[len(stockOverrides):]),'disjoint ordered selector ranges');overrides.extend(addition)
  assets[path]=enc({**model,'overrides':overrides});carrierReceipts[carrier]={'stockSHA256':sha(original),'fallbackFile':fb,'fallbackModel':fref,'fallbackSHA256':sha(assets[fb]),'overrideCount':len(overrides)}
  for entry in group:
   for blockValue in (0,1):
    x=entry['code'];need(route(overrides,x,blockValue,fref)==(entry['blockingModel'] if blockValue and entry['blockingModel'] else entry['model']),'actual exact signature route '+entry['identity']);need(route(overrides,x+1,blockValue,fref)==route(stockOverrides,x+1,blockValue,fref),'signature guarded fallback')
  if basic is not None:
   for r in [r for r in basicRows if r['carrier']=='minecraft:'+carrier]:
    blockpose=r['blockingPose'];x=r['code'];bbase='origins_basic_all_review:item/fallback/'+carrier
    for blockValue in (0,1):
     need(route(overrides,x,blockValue,fref)==(blockpose['model'] if blockValue and blockpose else r['model']),'preserved exact basic candidate');need(route(overrides,x+1,blockValue,fref)==route(stockOverrides,x+1,blockValue,bbase),'preserved exact basic fallback')
 if basic is not None:bz.close()
 stock.close();proof={'schema':'origins/stage33-signature-native-carrier-review/1','sourceChoicesSHA256':CHOICES,'sourceHistoricalReceiptSHA256':EVIDENCE,'historicalArchiveReconstructed':False,'nativeCarrierIndexSHA256':INDEX,'stockClientSHA1':CLIENT,'basicV2PackSHA256':BASIC if basic else None,'reviewOnly':True,'mounted':False,'nativeClientVerified':False,'nativeIssuance':False,'artApproved':False,'selectedCount':len(selected),'heldCount':9,'baseBasicCount':len(basicRows),'carrierReceipts':carrierReceipts,'items':records}
 assets[MANIFEST]=enc(proof);assets['pack.mcmeta']=enc({'pack':{'pack_format':34,'description':'ORIGINS exact signature-native carrier visual review OFF'+(' + preserved basic V2' if basic else '')}})
 with ZipFile(out,'x') as z:
  for k,v in sorted(assets.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 return proof
if __name__=='__main__':
 p=ArgumentParser();
 for k in ('index','client','sources','out'):p.add_argument(k,type=Path)
 p.add_argument('--basic',type=Path);a=p.parse_args();r=build(a.index,a.client,a.sources,a.out,a.basic);print(r['selectedCount'],r['baseBasicCount'],sha(a.out.read_bytes()))
