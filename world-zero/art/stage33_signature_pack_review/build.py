"""Independent optional Stage33 signature item-display visual review.
No active selection, equip authority, owned serial, worn armor or animated bow claim."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256,sha1
from io import BytesIO
import json,sys
from PIL import Image
HERE=Path(__file__).resolve().parent;ART=HERE.parent;W=ART.parent
sys.path.insert(0,str(W/'equipment'))
from signature_equipment_registry import _pieces,_audit_pack,CATALOG,slug
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
DROP='b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137'
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
N='origins_signature_design';ROOT='assets/'+N+'/';STOCK='assets/minecraft/models/item/heart_of_the_sea.json';FALLBACK=N+':item/vanilla_fallback'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(raw):return sha256(raw).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def route(overrides,code):
 result=FALLBACK
 for p in overrides:
  if code<p['predicate']['custom_model_data']:break
  result=p['model']
 return result
def build(catalog,stage,client,drop,sources):
 raw=catalog.read_bytes();need(digest(raw)==CATALOG and digest(stage.read_bytes())==STAGE and sha1(client.read_bytes()).hexdigest()==CLIENT and digest(drop.read_bytes())==DROP,'exact canonical stage33 and independent drop scope')
 pieces,roots,reserved=_pieces(json.loads(raw));need(len(pieces)==106 and len(roots)==90 and len(reserved)==204,'exact reservations')
 # The current 33 datapacks and the independently built drop pack only. No arbitrary pack co-install approval.
 scoped={}
 with ZipFile(stage) as z:
  names=[n for n in z.namelist() if '/datapacks/' in n and n.endswith('.zip')];need(len(names)==33,'exact stage33 nested pack count')
  for n in sorted(names):scoped[n.rsplit('/',1)[1]]=_audit_pack(z.read(n),reserved)
 scoped['independent-drop-candidate']=_audit_pack(drop.read_bytes(),reserved)
 with ZipFile(client) as z:
  vanilla=z.read(STOCK);need(json.loads(vanilla)=={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/heart_of_the_sea'}},'exact official stock fallback')
 sr=json.loads((sources/'Sources.json').read_text());by={s['candidate']:s for s in sr};need(len(by)==len(sr)==189,'exact complete source candidate inventory')
 choice=json.loads((HERE/'choices.json').read_text());rows=choice['items'];need(choice['reviewOnly'] is True and len(rows)==106 and {r['identity'] for r in rows}==set(pieces),'exact choice roster')
 files={ROOT+'models/item/vanilla_fallback.json':vanilla};overrides=[];receipt=[];selected={}
 def icon(s,expected,p):
  need(s['identity']==p.identity and s['label']==p.label and s['family']==p.family,'exact same-family source')
  for k,h in s['sourceFiles'].items():need(digest((ART/k).read_bytes())==h,'source changed '+k)
  b=(sources/s['candidate']/'icon.png').read_bytes();im=Image.open(BytesIO(b)).convert('RGBA')
  need(digest(b)==s['iconPNG'] and digest(im.tobytes())==s['iconRGBA']==expected and im.width==im.height and im.width in (16,32),'exact raw inventory art')
  need(im.getchannel('A').getextrema()==(0,255) and min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<im.width,'native transparent border')
  return b,im.width
 for r in rows:
  p=pieces[r['identity']];need(p.label==r['label'],'exact name')
  e={'identity':p.identity,'family':p.family,'species':p.species,'role':p.role,'label':p.label,'designSlot':p.slot,'nameAndSlotEvidence':p.name_and_slot_evidence,'familyApproval':p.family_approval,'modelReservation':p.model,'fallbackReservation':p.model+1 if p.model else None,'mode':r['mode'],'reason':r['reason'],'canEquip':False,'wornGeometryProved':False,'drawOrDualStateProved':False,'nativeIssuanceProved':False,'artApproved':False,'selectedInOptionalArchive':False}
  if r['mode']=='unallocated':
   need(p.model is None and p.slot is None,'only exact unresolved rows');receipt.append(e);continue
  need(p.model is not None and p.model+1 in reserved,'exact resolved reservation')
  if r['mode']=='hold':
   if 'reference' in r:
    s=by[r['reference']];b,n=icon(s,r['referenceRGBA'],p);path=ROOT+'textures/review_unbound/'+p.family.lower()+'/'+slug(p.label)+'.png';files[path]=b;e.update(unboundReference=path,referenceSource=s['candidate'],rawRGBA=r['referenceRGBA'],size=n)
   receipt.append(e);continue
  stem='item/'+p.family.lower()+'/'+slug(p.label);ref=N+':'+stem;tx=ROOT+'textures/'+stem
  inv=by[r['inventoryCandidate']];b,n=icon(inv,r['inventoryRGBA'],p)
  e.update(selectedInOptionalArchive=True,prospectiveModel=ref,inventoryCandidate=inv['candidate'],inventorySourceFiles=inv['sourceFiles'],inventoryRGBA=r['inventoryRGBA'],inventoryPNG=digest(b),size=n)
  if r['mode']=='flat':
   files[tx+'.png']=b;j={'parent':'minecraft:item/generated','textures':{'layer0':ref}};e.update(cuboids=0,referenceTexture=ref)
  elif r['mode']=='model':
   s=by[r['candidate']];need(s['identity']==p.identity,'model exact name')
   for k,h in s['sourceFiles'].items():need(digest((ART/k).read_bytes())==h,'source model changed')
   m=next(q for q in s['models'] if q['key']==r['model']);model=sources/s['candidate']/m['key'];oldraw=(model/'model.json').read_bytes();atlas=(model/'atlas.png').read_bytes()
   need(digest(oldraw)==r['modelSHA256']==m['jsonSHA256'] and digest(atlas)==r['atlasSHA256']==m['atlasSHA256'],'selected original exact geometry and atlas')
   j=json.loads(oldraw);need(j.get('elements') and len(j['elements'])==m['cuboids'] and m['guiWorstMargin']>0 and 'overrides' not in j and 'parent' not in j,'independent safe cuboids')
   need(len(set(j['textures'].values()))==1,'one original atlas')
   refatlas=ref+'_atlas';oldtex=dict(j['textures']);j['textures']={k:refatlas for k in oldtex}
   original=json.loads(oldraw);need({k:v for k,v in j.items() if k!='textures'}=={k:v for k,v in original.items() if k!='textures'},'only atlas resource references change')
   files[tx+'_atlas.png']=atlas;files[tx+'_inventory.png']=b;e.update(cuboids=m['cuboids'],geometrySource=s['candidate'],geometrySourceFiles=s['sourceFiles'],priorExactModelSHA256=digest(oldraw),atlasPNG=digest(atlas),atlasSize=m['atlasSize'],referenceTexture=refatlas,inventoryReferenceTexture=ref+'_inventory',guiWorstMargin=m['guiWorstMargin'],heldPosesPreserved=m['heldPoses'],originalTextureKeys=sorted(oldtex))
  else:raise ValueError('unknown visual choice')
  files[ROOT+'models/'+stem+'.json']=enc(j);e['candidateModelSHA256']=digest(files[ROOT+'models/'+stem+'.json'])
  code=p.model;need(code not in selected,'duplicate selected reservation');selected[code]=ref;overrides.extend([{'predicate':{'custom_model_data':code},'model':ref},{'predicate':{'custom_model_data':code+1},'model':FALLBACK}])
  receipt.append(e)
 overrides.sort(key=lambda q:q['predicate']['custom_model_data'])
 exact={o['predicate']['custom_model_data'] for o in overrides};need(len(exact)==2*len(selected),'exact fallbacks')
 checks={-2**31,0,2**31-1,*reserved}
 for x in exact:checks.update((x-1,x,x+1))
 for code in checks:need(route(overrides,code)==selected.get(code,FALLBACK),'unselected/unknown integer leaks')
 files[STOCK]=enc({**json.loads(vanilla),'overrides':overrides})
 files['pack.mcmeta']=enc({'pack':{'pack_format':34,'description':'ORIGINS / Stage33 signature item-display REVIEW only'}})
 families={x['family'] for x in receipt if x['selectedInOptionalArchive']};mode={k:sum(x['mode']==k for x in receipt) for k in ('model','flat','hold','unallocated')}
 need(mode=={'model':42,'flat':55,'hold':5,'unallocated':4} and len(families)==89,'explicit review selection count')
 report={'schema':'origins/stage33-signature-art-review/1','reviewOnly':True,'artApproval':False,'mountAuthorized':False,'nativeClientObserved':False,'nativeEquipOrIssuance':False,'wornArmorGeometryClaimed':False,'activeSelectorClaimed':False,'catalogSHA256':CATALOG,'stageSHA256':STAGE,'dropCandidateSHA256':DROP,'clientSHA1':CLIENT,'exactPureDescriptorSourceSHA256':digest((W/'equipment/signature_equipment_registry.py').read_bytes()),'sourceChoicesSHA256':digest((HERE/'choices.json').read_bytes()),'namedPieces':106,'resolvedReservations':102,'rootFamilyCount':90,'familiesSelectedForReview':89,'familiesHeldWithoutSelector':sorted(set(roots)-families),'modeCounts':mode,'selectorCount':len(overrides),'cuboidsSelected':sum(x.get('cuboids',0) for x in receipt),'nativeModelFileCount':len(selected)+2,'pngCount':sum(k.endswith('.png') for k in files),'thresholdProbeCount':len(checks),'auditedStage33Packs':scoped,'arbitraryCoInstallCertified':False,'items':receipt}
 files['origins-stage33-signature-review.json']=enc(report)
 need(all(n.startswith(ROOT+'textures/') for n in files if n.endswith('.png')),'no redistributed stock bitmap')
 out=BytesIO()
 with ZipFile(out,'w') as z:
  for n,v in sorted(files.items()):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 return out.getvalue(),report
if __name__=='__main__':
 p=ArgumentParser()
 for n in ('catalog','stage','client','drop','sources','out'):p.add_argument(n,type=Path)
 a=p.parse_args();raw,report=build(a.catalog,a.stage,a.client,a.drop,a.sources)
 with a.out.open('xb') as f:f.write(raw)
 print(digest(raw),report['modeCounts'],report['cuboidsSelected'],report['pngCount'])
