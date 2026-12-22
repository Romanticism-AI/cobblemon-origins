"""Exact 376 inventory routes with optional additive wear resource/data review. OFF only."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from collections import Counter
import json,math
from PIL import Image
SIG='c2d4b3b356d9426ac056c9bf602fb4efd957bbe3cb5f5fb55b5a45acf92dc4f9';DROP='b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137';BASIC_WEAR_RES='c836abe3109029455fef7456f993102927879ce8e58e605f8a37e2b15a206991';BASIC_WEAR_DATA='2d6d3a18a11e72f668b741191c9820fc6a50866343b69ebc7dbc2351eac72fad';PILOT_WEAR='2261fdd85142944a86c70bdad3aa649113f8ff0f557adfbcce20a3418c27de0a';ATLAS='assets/minecraft/atlases/armor_trims.json';MANIFEST='origins-complete-visual-review.json'
sha=lambda r:sha256(r).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def enc(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def read(path,digest):
 need(sha(path.read_bytes())==digest,'exact review pack '+path.name)
 with ZipFile(path) as z:
  ns=z.namelist();need(len(ns)==len(set(ns)) and all(not n.startswith('/') and '..' not in n.split('/') for n in ns),'unique clean archive paths');return {n:z.read(n) for n in ns}
def independent_merge(target,source,skip=()):
 for n,v in source.items():
  if n in skip:continue
  need(n not in target,'duplicate resource path '+n);target[n]=v

def uv_audit(files,rows):
 models=set();faces=0;atlas=set()
 for r in rows:
  if r.get('cuboids',0)<=0:continue
  models.add(r['modelFile'])
  if r.get('blockingFile'):models.add(r['blockingFile'])
  if r.get('blockingPose'):models.add(r['blockingPose']['file'])
 for p in sorted(models):
  d=json.loads(files[p]);need(d.get('elements') and d.get('textures'),'geometry required')
  for e in d['elements']:
   need(set(e['faces'])=={'north','south','east','west','up','down'},'six explicit faces '+p)
   for f,s in e['faces'].items():
    u=s.get('uv');need(isinstance(u,list) and len(u)==4 and all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=16 for v in u) and abs(u[0]-u[2])>0 and abs(u[1]-u[3])>0,'nondegenerate normalized UV '+p+' '+f)
    ref=s['texture'];need(ref.startswith('#') and ref[1:] in d['textures'],'face texture indirection '+p);ref=d['textures'][ref[1:]];tex='assets/'+ref.replace(':','/textures/',1)+'.png';need(tex in files,'atlas texture exists '+tex);atlas.add(tex);faces+=1
 for tex in atlas:
  im=Image.open(BytesIO(files[tex]));need(im.width>0 and im.height>0 and (im.width&(im.width-1))==0 and (im.height&(im.height-1))==0,'positive power-of-two atlas '+tex)
 need(len(models)==110 and faces==13716 and len(atlas)==96,'exact 3D UV and atlas coverage')
 return {'geometryAndRaisedModels':len(models),'explicitNondegenerateUVFaces':faces,'distinctOriginalAtlasPNGs':len(atlas)}

def merge(combined,drop,out,wear_resource=None,wear_data=None,wear_pilot=None,data_out=None):
 a=read(combined,SIG);d=read(drop,DROP);files=dict(a);independent_merge(files,d,('pack.mcmeta',));s=json.loads(a['origins-stage33-signature-native-review.json']);b=json.loads(a['origins-basic-all-preview.json']);dr=json.loads(d['origins-stage33-drop-review.json']);need(s['selectedCount']==97 and len(b['items'])==126 and len(dr['items'])==153,'complete inventory route roster')
 codes={};rows=[]
 for r in s['items']+b['items']:
  code=r.get('code');
  if code is not None:
   for x in (code,code+1):need(x not in codes,'global reserved code/sentinel collision');codes[x]=r['identity']
  if r.get('selected',True):rows.append({'identity':r['identity'],'label':r.get('label',r['identity'].split('/')[-1].replace('_',' ').title()),'carrier':r['carrier'],'code':code,'model':r['model'],'iconFile':r.get('iconFile',r.get('referenceIconFile')),'iconSHA256':r.get('iconSHA256',r.get('sourceOriginalInventoryPNG')),'iconRGBA':r.get('iconRGBA',r.get('sourceOriginalInventoryRGBA')),'sourceArtReview':True})
 for r in dr['items']:
  code=r['modelId']
  for x in (code,code+1):need(x not in codes,'global drop code/sentinel collision');codes[x]=r['identity']
  rows.append({'identity':r['identity'],'label':r['label'],'carrier':'minecraft:prismarine_crystals','code':code,'model':r['modelPath'],'iconFile':'assets/'+r['modelPath'].replace(':','/textures/',1)+'.png','iconSHA256':r['pngSha256'],'iconRGBA':r['rgbaSha256'],'sourceArtReview':True,'historicalQualityHold':r['qualityHold']})
 need(len(codes)==(102+126+153)*2 and len(rows)==376 and len({r['identity']for r in rows})==376,'all global reservations and selected routes')
 for r in rows:
  raw=files[r['iconFile']];im=Image.open(BytesIO(raw)).convert('RGBA');need(sha(raw)==r['iconSHA256'] and sha(im.tobytes())==r['iconRGBA'] and im.size in ((16,16),(32,32)) and im.getchannel('A').getextrema()==(0,255) and min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<im.width,'exact source original native icon pixels '+r['identity'])
 actual_carriers={p for p in files if p.startswith('assets/minecraft/models/item/') and p.endswith('.json')};need(actual_carriers=={'assets/minecraft/models/item/'+r['carrier'].split(':')[1]+'.json' for r in rows},'exact seven unique vanilla carrier files');uv=uv_audit(files,s['items']+b['items']);wearproof=None
 if any(x is not None for x in (wear_resource,wear_data,wear_pilot,data_out)):
  need(all(x is not None for x in (wear_resource,wear_data,wear_pilot,data_out)),'complete paired wearable inputs required')
  br=read(wear_resource,BASIC_WEAR_RES);bd=read(wear_data,BASIC_WEAR_DATA);pw=read(wear_pilot,PILOT_WEAR);pr={k.removeprefix('OPTIONAL_RESOURCE_REVIEW/'):v for k,v in pw.items() if k.startswith('OPTIONAL_RESOURCE_REVIEW/')};pd={k.removeprefix('OPTIONAL_DATA_REVIEW/'):v for k,v in pw.items() if k.startswith('OPTIONAL_DATA_REVIEW/')}
  independent_merge(files,br,('pack.mcmeta',ATLAS));independent_merge(files,pr,('pack.mcmeta',ATLAS));arr=[*json.loads(br[ATLAS])['sources'],*json.loads(pr[ATLAS])['sources']];need(len(arr)==2 and len({v for src in arr for v in src['textures']})==20 and sum(len(src['textures']) for src in arr)==20,'exact 20 separate trim UV sources');files[ATLAS]=enc({'sources':arr})
  dat=dict(bd);independent_merge(dat,pd,('pack.mcmeta',));dat['pack.mcmeta']=enc({'pack':{'pack_format':48,'description':'ORIGINS merged 11 trim-registry visual review OFF'}})
  pattern=[n for n in dat if '/trim_pattern/' in n];need(len(pattern)==11 and all(json.loads(dat[n])['template_item']=='minecraft:structure_void' for n in pattern),'11 original inert trim pattern descriptors')
  write(data_out,dat);wearproof={'basicWearResourceSHA256':BASIC_WEAR_RES,'basicWearDataSHA256':BASIC_WEAR_DATA,'pilotWearReviewSHA256':PILOT_WEAR,'mergedDataReviewSHA256':sha(data_out.read_bytes()),'patternCandidates':11,'trimUvTextureCandidates':20,'additiveAtlasSourceCount':2,'wearableComponentProposals':38,'signatureGuardianDetachedEligible':False}
 files['pack.mcmeta']=enc({'pack':{'pack_format':34,'description':'ORIGINS 376 inventory visual review OFF'+(' + 11 wearable pattern candidates' if wearproof else '')}})
 proof={'schema':'origins/stage33-complete-inventory-visual-review/1','source223SHA256':SIG,'historicalDropArtifactSHA256':DROP,'basicInventoryCount':126,'signatureInventoryCount':97,'dropInventoryCount':153,'selectedInventoryRoutes':len(rows),'allResolvedGlobalReservationPairs':len(codes)//2,'globallyDisjointThresholdCount':len(codes),'actualStockCarrierFiles':sorted(actual_carriers),'sevenDistinctCarriers':True,'sourceIconBytesPreserved':376,'historicalQualityHoldsRetained':sum(bool(r.get('historicalQualityHold'))for r in rows),'uvAudit':uv,'wearableReview':wearproof,'mounted':False,'nativeClientVerified':False,'nativeIssuance':False,'visualApproval':False,'items':rows}
 files[MANIFEST]=enc(proof);write(out,files);return proof

def write(out,files):
 with ZipFile(out,'x') as z:
  for n,v in sorted(files.items()):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('combined','drop','out'):p.add_argument(k,type=Path)
 for k in ('wear_resource','wear_data','wear_pilot','data_out'):p.add_argument('--'+k.replace('_','-'),type=Path)
 a=p.parse_args();v=merge(a.combined,a.drop,a.out,a.wear_resource,a.wear_data,a.wear_pilot,a.data_out);print(v['selectedInventoryRoutes'],v['uvAudit'],sha(a.out.read_bytes()))
