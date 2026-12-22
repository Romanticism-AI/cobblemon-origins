"""Separate immutable all126 visual-stack candidate: exact CMD and untinted armor item icon variant."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from PIL import Image
BASE='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
ITEM_PACK='9a149e1fed7c559694de9423e35350cf8e39eedff5d71739daa3b438858fad3c'
WEAR='be38ea678a412c08cd105bdea0cc569c57c58ade98fc5ecc99cf8782be01eea4'
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
META='origins-basic-all-preview.json'
BLANK='origins_basic_all_review:item/transparent_tint_layer'
BLANK_FILE='assets/origins_basic_all_review/textures/item/transparent_tint_layer.png'
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def compact(d):return json.dumps(d,separators=(',',':'),sort_keys=True).encode()
def archive(files,out):
 with ZipFile(out,'x') as z:
  for name,raw in sorted(files.items()):
   zi=ZipInfo(name,date_time=(2026,1,1,0,0,0));zi.compress_type=ZIP_DEFLATED;z.writestr(zi,raw)
def pin(path,sha):raw=path.read_bytes();need(digest(raw)==sha,'wrong exact review input '+path.name);return raw
def build(basic,item,wear,client,out):
 raw=pin(basic,BASE);base=json.loads(raw);need(not base['nativeIssuance'] and len(base['rows'])==126,'inactive basic index')
 pin(item,ITEM_PACK);pin(wear,WEAR);need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact stock client')
 need(not out.exists(),'refuse overwrite');out.mkdir()
 rr={r['identity']:r for r in base['rows']};ids=sorted(rr)
 with ZipFile(item) as z:
  files={n:z.read(n) for n in z.namelist()};manifest=json.loads(files[META])
 need(not manifest['mounted'] and not manifest['nativeIssuance'] and manifest['basicNativeIndexSHA256']==BASE and len(manifest['items'])==126,'exact inactive item manifest')
 original_manifest_sha=digest(files[META]);models={v['identity']:v for v in manifest['items']};need(set(models)==set(rr),'exact 126 selector identities')
 tmp=BytesIO();Image.new('RGBA',(16,16)).save(tmp,format='PNG',compress_level=9);files[BLANK_FILE]=tmp.getvalue()
 original_models={};rows=[]
 with ZipFile(wear) as z:
  wp=json.loads(z.read('Review-Only.json'));need(not wp['registeredOrMounted'] and wp['basicNativeIndexSHA256']==BASE and len(wp['armorComponentProposals'])==36,'inactive wearable proposal')
  splitpacks={}
  for name in ('OPTIONAL_RESOURCE_REVIEW','OPTIONAL_DATA_REVIEW'):
   splitpacks[name]={p[len(name)+1:]:z.read(p) for p in z.namelist() if p.startswith(name+'/')}
  patterns={k:json.loads(splitpacks['OPTIONAL_DATA_REVIEW']['data/origins_wear/trim_pattern/'+k.split(':')[1]+'.json']) for k in wp['patterns']}
  materials={}
  with ZipFile(client) as c:
   for k,v in wp['materialReferences'].items():
    raw=c.read('data/minecraft/trim_material/'+k+'.json');need(digest(raw)==v['jsonSHA256'],'exact material registry value')
    materials['minecraft:'+k]=json.loads(raw)
 for i,id_ in enumerate(ids):
  r=rr[id_];v=models[id_];code=670000+2*i;carrier=r['nativeCarrierProposal'];slug=carrier.split(':')[1]
  need(v['code']==code and v['fallback']==code+1 and v['carrier']==carrier,'selector identity carrier')
  path=v['modelFile'];raw=files[path];need(digest(raw)==v['modelSHA256'] and digest(files[v['textureFile']])==v['textureSHA256'] and digest(files[v['referenceIconFile']])==v['sourceOriginalInventoryPNG'],'exact model/texture references')
  override=json.loads(files['assets/minecraft/models/item/'+slug+'.json'])['overrides']
  need({'predicate':{'custom_model_data':code},'model':v['model']} in override,'missing exact selector')
  block=v['blockingPose']
  if r['slot']=='shield':
   need(block and digest(files[block['file']])==block['sha256'] and {'predicate':{'custom_model_data':code,'blocking':1},'model':block['model']} in override,'exact blocking selector')
  else:need(block is None,'unexpected blocking model')
  w=wp['armorComponentProposals'].get(id_)
  if w is not None:
   need(r['slot'] in ('head','chest','legs','feet') and carrier.startswith('minecraft:leather_') and w['nativeCarrierProposal']==carrier and not w['approvedForIssue'],'exact wearable identity')
   old=json.loads(raw);need(old['parent']=='minecraft:item/generated' and set(old['textures'])=={'layer0'},'original flat icon path')
   image=old['textures']['layer0'];new={'parent':old['parent'],'textures':{'layer0':BLANK,'layer1':image,'particle':image}}
   original_models[id_]=digest(raw);files[path]=compact(new)
   v['modelSHA256']=digest(files[path]);v['formerModelSHA256']=original_models[id_];v['wearableTintIsolation']='layer0 transparent; original icon layer1'
  else:need(r['slot'] not in ('head','chest','legs','feet'),'missing wearable proposal')
  rows.append({'identity':id_,'carrier':carrier,'slot':r['slot'],'tier':r['tier'],'code':code,'modelSHA256':v['modelSHA256'],'blockingModelSHA256':None if block is None else block['sha256'],'wear':None if w is None else {'rgb':w['dyed_color']['rgb'],'pattern':w['trim']['pattern'],'material':w['trim']['material']}})
 need(len(original_models)==36,'exact wearable tint fix count')
 manifest['wearableTintIsolation']={'parentPackSHA256':ITEM_PACK,'originalManifestSHA256':original_manifest_sha,'transparentLayer0SHA256':digest(files[BLANK_FILE]),'isolatedArmorIconCount':36,'referenceIconsUnchanged':True,'mounted':False}
 files[META]=compact(manifest)
 item_out=out/'ORIGINS-All126-Untinted-Armor-Items-OFF.zip';res_out=out/'ORIGINS-Wearable-Resources-OFF.zip';data_out=out/'ORIGINS-Wearable-Data-OFF.zip'
 archive(files,item_out);archive(splitpacks['OPTIONAL_RESOURCE_REVIEW'],res_out);archive(splitpacks['OPTIONAL_DATA_REVIEW'],data_out)
 index={'schema':'origins/stage33-basic-visual-stack-index/2','basicIndexSHA256':BASE,'parentItemPackSHA256':ITEM_PACK,'wearableReviewSHA256':WEAR,'itemPackSHA256':digest(item_out.read_bytes()),'wearableResourcePackSHA256':digest(res_out.read_bytes()),'wearableDataPackSHA256':digest(data_out.read_bytes()),'itemManifestSHA256':digest(files[META]),'stockClientSHA1':CLIENT,'nativeIssuance':False,'mountAuthorized':False,'rows':rows,'patterns':patterns,'materials':materials}
 (out/'stage33_basic_visual_stack_index.json').write_bytes(compact(index)+b'\n')
 return index
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('basic','item','wear','client','out'):p.add_argument(k,type=Path)
 a=p.parse_args();print(json.dumps(build(a.basic,a.item,a.wear,a.client,a.out),indent=2))
