"""Independent optional Java 1.21.1 stage33 inventory review. No runtime mount or issuance.
Cross-witnesses the exact structural 153 registry and stage33 native serialized stack index."""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
from tempfile import TemporaryDirectory
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image
import json,sys
HERE=Path(__file__).resolve().parent;ART=HERE.parent;W=ART.parent
sys.path[:0]=[str(ART/'proposal_drop_identity_hand32'),str(ART/'early_drop_proposal_art'),str(ART/'signed_drop_native16_candidates'),str(ART),str(W/'wildlife')]
from export import export as proposal_export,prior_images,JUDGMENT
from audit_coverage import audit,render,glyph,DROP_STUDIES,MATERIAL,PIXEL
from render_proposal import audit as early_audit
from signature_drop_resource_review import selected
from drop_item_registry import _descriptor
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REG='c644d732cc456375019f3dc7ff3d8e2d4ae10c8ce2c958407f699e4a6a6faa1e'
STAGE='8efbd27786c9f0100bb41f5ef56f0d82a4db04ca7287cacc556658b1ea5acc30'
BASE='e95a1e3e14e1a127ad8c05f9257f20b00943680a01d64363cb825aba24cf95c2'
ROOT='assets/origins_drop/';VANILLA='assets/minecraft/models/item/prismarine_crystals.json'
FALLBACK='origins_drop:item/base_prismarine_crystals'
NEW32={'Colored Feather','Chime Tongue','Rat Tail'}
RETAIN16={'Basalt Knuckle','Magikarp Scale','Psyduck Bill'}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(x):return sha256(x).hexdigest()
def enc(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()
def png(im):
 b=BytesIO();im.save(b,'PNG');return b.getvalue()
def source_rasters(catalog):
 rows=audit(catalog);by={(r['name'],r['category']):r for r in rows['items']}
 ims={}
 for r in json.loads((ART/'signed_drop_native16_candidates/manual.json').read_text())['studies']:
  m=r['manual'];ims[m['name']]=render(r)
 for r in json.loads((ART/'material_native_alternatives/manual.json').read_text())['studies']:
  n=r['manual']['name']
  if n in MATERIAL:ims[n]=render(r)
 for _,n,rs,pal,_ in DROP_STUDIES:
  if n in PIXEL:ims[n]=glyph(rs,pal)
 need(len(ims)==len(by)==136 and all(digest(ims[n].tobytes())==row['rgbaSha256'] for (n,c),row in by.items()),'exact signed art provenance')
 return ims,by
def build(catalog,registry,stage,base):
 need(digest(catalog.read_bytes())==CAT and digest(registry.read_bytes())==REG and digest(stage.read_bytes())==STAGE and digest(base.read_bytes())==BASE,'exact catalog, structural/native indexes, prior 136 archive')
 r=json.loads(registry.read_bytes());s=json.loads(stage.read_bytes())
 need(r['runtimeEnabled'] is False and r['artAssigned'] is False and s['nativeApproval'] is False and s['catalog']==CAT and len(s['families'])==90 and len(s['slots'])==50,'exact inactive evidence')
 desc={x['identity']:x for x in r['descriptors']};need(len(desc)==153 and desc.keys()==s['items'].keys(),'exact all identities')
 for i,x in desc.items():
  n=s['items'][i];need(n['count']==1 and n['id']==x['carrier']=='minecraft:prismarine_crystals','exact native carrier')
  c=n['components'];need(set(c)=={'minecraft:custom_data','minecraft:custom_model_data','minecraft:item_name'},'exact native serialization')
  need(c['minecraft:custom_data']=={'origins_drop':{'id':i,'schema':1}} and c['minecraft:custom_model_data']==x['modelId'] and json.loads(c['minecraft:item_name'])==x['label'],'native name/code/data identity mismatch')
  need(x['reservedFallbackThreshold']==x['modelId']+1 and x['prospectiveArtPath']=='origins_drop:item/'+i.split(':')[1],'exact reserved code/path')
 expected_members={f:{i for i in v['identities']} for f,v in s['families'].items()}
 canonical_and_proposal={f:set() for f in expected_members}
 for group in r['canonical']+r['proposed']:
  for x in group['drops']:canonical_and_proposal[x['family']].add(x['identity'])
 need(expected_members==canonical_and_proposal,'exact all 90 family membership')
 signed,source=source_rasters(catalog);early,ep=early_audit(ART/'early_drop_proposal_art/manual.json',catalog);ei={p['name']:(im,p) for _,im,p in early}
 prior=prior_images();new={}
 with TemporaryDirectory(prefix='origins-stage33-art-') as t:
  d=Path(t)/'art';proposal=proposal_export(catalog,registry,d);proposals={p['identity']:p for p in proposal['items'] if p['origin']=='proposal_only'}
  for name in NEW32|RETAIN16:
   p=d/(name.lower().replace(' ','_')+'_new32.png');new[name]=Image.open(p).convert('RGBA').copy()
 need(set(ei).isdisjoint(new) and len(ei)==11 and len(new)==6 and len(proposals)==17,'exact early 17 art')
 quality=json.loads((ART/'signed_drop_native16_candidates/quality_holds.json').read_text())['holds']
 oldfiles={}
 with ZipFile(base) as z:
  need(len(z.namelist())==len(set(z.namelist()))==276,'exact prior layout');oldfiles={n:z.read(n) for n in z.namelist()}
 oldmanifest=json.loads(oldfiles['origins-signed-drop-review.json']);oldicons={x['identity']:x for x in oldmanifest['icons']};need(len(oldicons)==136,'exact prior signed pack')
 files={};overrides=[];entries=[];ids=[]
 fallback={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/prismarine_crystals'}}
 files[ROOT+'models/item/base_prismarine_crystals.json']=oldfiles[ROOT+'models/item/base_prismarine_crystals.json']
 need(json.loads(files[ROOT+'models/item/base_prismarine_crystals.json'])==fallback,'exact prior fallback')
 for identity,x in sorted(desc.items(),key=lambda kv:kv[1]['modelId']):
  name=x['label'];category=x['category'];path=x['prospectiveArtPath'];stem=identity.split(':')[1];code=x['modelId']
  tex=ROOT+'textures/item/'+stem+'.png';model=ROOT+'models/item/'+stem+'.json'
  if x['origin']=='canonical':
   im=signed[name];sr=source[(name,category)];origin=sr['source'];status=sr['status'];hold=quality.get(name)
   need(oldicons[identity]['rgbaSha256']==digest(im.tobytes()) and oldicons[identity]['modelId']==code,'signed previous exact model/raster')
  elif name in NEW32|RETAIN16:
   p=proposals[identity];im=new[name] if name in NEW32 else prior[name]
   origin=p['source'] if name in NEW32 else p['priorSource'];status='new hand32 preferred study' if name in NEW32 else 'prior native16 retained';hold=JUDGMENT[name]
   need(digest(im.tobytes())==(p['rgbaSha256'] if name in NEW32 else p['priorRgbaSha256']),'exact previous proposal comparison raw RGBA')
  else:
   im,p=ei[name];origin='early_drop_proposal_art/manual.json';status='published exact-name study source';hold=p['heldAmbiguity'];need(digest(im.tobytes())==proposals[identity]['rgbaSha256'],'early source raster')
  n=im.width;need(im.mode=='RGBA' and im.height==n and n in (16,32) and min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<n,'native size and transparent margin')
  need(set(im.getchannel('A').getdata())=={0,255},'only fully opaque/transparent native pixels')
  files[tex]=png(im);files[model]=enc({'parent':'minecraft:item/generated','textures':{'layer0':path}})
  if x['origin']=='canonical':need(files[tex]==oldfiles[tex] and files[model]==oldfiles[model],'byte-identical existing 136 texture/model')
  overrides.extend([{'predicate':{'custom_model_data':code},'model':path},{'predicate':{'custom_model_data':code+1},'model':FALLBACK}])
  entries.append({'identity':identity,'label':name,'category':category,'origin':x['origin'],'modelId':code,'fallback':code+1,'modelPath':path,'source':origin,'sourceStatus':status,'size':n,'rgbaSha256':digest(im.tobytes()),'pngSha256':digest(files[tex]),'qualityHold':hold,'visualApproval':False})
  ids.append(code)
 need(len(ids)==len(set(ids))==153 and len(overrides)==len({o['predicate']['custom_model_data'] for o in overrides})==306,'exact selector reservations')
 need(all(code<2**24 for code in ids),'exact float representation')
 exact={x['modelId']:x['modelPath'] for x in entries};thresholds=[o['predicate']['custom_model_data'] for o in overrides];need(thresholds==sorted(thresholds),'strict increasing thresholds')
 checks={-(2**31),0,2**31-1}
 for code in thresholds:checks.update({code-1,code,code+1})
 for code in checks:
  got=selected(overrides,code) or FALLBACK;need(got==exact.get(code,FALLBACK),'unknown integer selector spill')
  if code not in exact:need(got==FALLBACK,'fallback exact')
 files[VANILLA]=enc({**fallback,'overrides':overrides})
 files['pack.mcmeta']=enc({'pack':{'pack_format':34,'description':'ORIGINS stage33 153 drop visual REVIEW only - independent optional pack'}})
 report={'schema':'origins/stage33-drop-inventory-review/1','reviewOnly':True,'artApproval':False,'mountAuthorized':False,'productionMounted':False,'nativeClientObserved':False,'nativeIssuance':False,'catalogSHA256':CAT,'historicalRegistrySHA256':REG,'stage33NativeDescriptorIndexSHA256':STAGE,'prior136PackSHA256':BASE,'all136SignedTextureAndModelBytesPreserved':True,'families':90,'siteWitnesses':50,'identityCount':153,'originCounts':{'canonical':136,'proposal_only':17},'native16Count':150,'native32Count':3,'flatModelCount':155,'selectorThresholdCount':306,'sampledIntegerCodes':len(checks),'integerFallbackExact':True,'stockTextureFiles':0,'nativeClientDisplayUnverified':True,'coInstallUnverified':True,'items':entries}
 files['origins-stage33-drop-review.json']=enc(report)
 need(len(files)==310 and sum(n.endswith('.png') for n in files)==153 and all(n.startswith(ROOT+'textures/item/') for n in files if n.endswith('.png')),'exact standalone footprint; no stock images')
 out=BytesIO()
 with ZipFile(out,'w') as z:
  for n,v in sorted(files.items()):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 return out.getvalue(),report
if __name__=='__main__':
 p=ArgumentParser()
 for name in ('catalog','registry','stage','base','out'):p.add_argument(name,type=Path)
 a=p.parse_args();raw,report=build(a.catalog,a.registry,a.stage,a.base)
 with a.out.open('xb') as f:f.write(raw)
 print(digest(raw))
