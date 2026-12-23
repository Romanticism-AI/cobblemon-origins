"""Versioned optional 1.21.1 visual candidate on exact existing 376 routes.
Original selected archive remains untouched; no activation/title authority.
The independent 153 drop and 223 gear sources must be byte-exact ancestors.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
from io import BytesIO
from PIL import Image
import json,re,math
BASE='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30'
DROP='b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137'
GEAR='c2d4b3b356d9426ac056c9bf602fb4efd957bbe3cb5f5fb55b5a45acf92dc4f9'
DATA='211ad7d0309997b54c09cc9b4aac9ff2c1976ccc2744fbf9c0e5ccb1aae729e1'
PINS={'base':('historical-visual-rebuilt/ORIGINS-Complete376-Resource-OFF.zip',BASE),'drop':('historical-visual-rebuilt/historical153.zip',DROP),'equipment':('historical-visual-rebuilt/combined223.zip',GEAR),'data':('historical-visual-rebuilt/ORIGINS-Complete11-Trim-Data-OFF.zip',DATA),
'drop_overlay':('dec23-all34-drop-art-OFF/All34-TexturePatch-OFF.zip','392075e870a90c4dc56d138d6f950bb757bf65dd7c86c4f1e44d01ec803d4022'),'drop_proof':('dec23-all34-drop-art-OFF/Proof.json','9900ee1bb5085e6433cfe002d0bb8d15d10440299c498ab9cbaa561f38d81871'),
'signature_icons':('dec23-signature-inventory-v4-final2-OFF/Six-Signature-Inventory-OFF.zip','dc9dd92e6a422b53f22ab0a226b98f08b122d83e3f71013a6a5f8fa486bc2552'),'pilot_icons':('dec23-paid-pilot-inventory-final-OFF/Paid-Pilot-Inventory-OFF.zip','035abad0eed9f88d82fb2022f174fc9fa5862f5af1b86503bb7b51a2e874ef60'),
'windfeather':('dec23-windfeather-v3d-OFF/Windfeather-Bow-V3-OFF.zip','054ad51389e6e3b49cc7a77be685b4c9d58c738380b54a248733213dd64cb787'),'mantid':('dec23-mantid-inventory-v4c-OFF/Mantid-Inventory-V4-OFF.zip','357b39fd78498b1bd1252d3adaa3a78552c833c56fed78a014cd65f57e503123'),'bipolar':('dec23-bipolar-v3-OFF/Bipolar-Fork-V3-OFF.zip','5b2b4584577ece9b8c7fb26cd5b58d86792c4684a198151a1f4eb0260904f95b'),'pose':('dec23-selected-pose-margin-OFF/Selected-Pose-Margins-OFF.zip','2a2926da3566c2979477af8c88fa71e15e0546d9087b55e26a459e418dc3779d')}
DROP_REJECT={'Night Pollen':'New reads as a leaf or icy crystalline twig, rather than dust/pollen; neither candidate resolved, retain old.','Keystone Nodule':'New C-shaped socket resembles a ring; original more clearly a stone nodule.','Tension Fiber':'New broad gold loop loses the separate slender strand impression of the old art; retain old.'}
SIG_REJECT={'flockfork_sight':'Existing hand32 retains warmer wooden rails, gold eyelets and clearer feather; new similar metallic rods not improved.','trackplate_greaves':'Existing 32px has richer distinct plate/boot material; cleaner new has repetitive flat armored columns. Keep prior paid-pilot visual.','pursuit_horn':'Existing smoked ceramic curved horn is fuller and more recognizable; alternative loses bend and material. Keep prior paid-pilot visual.'}
POSE_CONTEXT={'boulder_mace':{'gui','fixed'},'topknot_pendant':{'fixed'},'mindcrest_staff':{'fixed'},'riverhull_shield':{'gui'}}
DROPR='origins-stage33-drop-review.json';SIGR='origins-stage33-signature-native-review.json';FULL='origins-complete-visual-review.json';BASIC='origins-basic-all-preview.json';SUCC='origins-unified-visual-candidate-v1.json'
def h(raw):return sha256(raw).hexdigest()
def need(v,msg):
 if not v:raise ValueError(msg)
def enc(v):return json.dumps(v,ensure_ascii=True,separators=(',',':'),sort_keys=True).encode()+b'\n'
def archive(files):
 f=BytesIO()
 with ZipFile(f,'w')as z:
  for n,b in sorted(files.items()):
   i=ZipInfo(n,(2026,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,b,compresslevel=9)
 return f.getvalue()
def unpack(raw):
 with ZipFile(BytesIO(raw))as z:
  names=z.namelist();need(len(names)==len(set(names))and all(not n.startswith('/')and '..'not in Path(n).parts and '\\'not in n for n in names),'safe exact archive paths');return {n:z.read(n)for n in names}
def tex_info(raw):
 a=Image.open(BytesIO(raw)).convert('RGBA');need(a.size in ((16,16),(32,32))and set(a.getchannel('A').tobytes())=={0,255},'native binary alpha');bb=a.getbbox();need(min(bb[:2])>0 and bb[2]<a.width and bb[3]<a.height,'clean alpha border');return h(raw),h(a.tobytes()),a.width

def build(source_root,out):
 out.mkdir(parents=True,exist_ok=False);inputs={}
 for key,(name,sha)in PINS.items():
  raw=(source_root/name).read_bytes();need(h(raw)==sha,'exact pinned '+key);inputs[key]=raw
 original=unpack(inputs['base']);f=dict(original);drop_base=unpack(inputs['drop']);gear_base=unpack(inputs['equipment']);need(all(original.get(n)==v for a in (drop_base,gear_base)for n,v in a.items()if n.startswith('assets/')),'exact 153 and 223 component assets preserved in base')
 d=json.loads(original[DROPR]);s=json.loads(original[SIGR]);b=json.loads(original[BASIC]);full=json.loads(original[FULL]);drop_rows={r['identity']:r for r in d['items']};sig_rows={r['identity']:r for r in s['items']};full_rows={r['identity']:r for r in full['items']};need(len(drop_rows)==153 and len(sig_rows)==106 and len(full_rows)==376 and len(b['items'])==126,'complete source rosters')
 changed=[];rejected=[];expected=set();new_assets=set();changes_by_id={}
 def replace(path,raw):
  need(path in original and original[path]!=raw,'actual existing different asset '+path);f[path]=raw;expected.add(path)
 def record(identity,kind,paths,why,source):
  changes_by_id.setdefault(identity,[]).append(kind);changed.append(dict(identity=identity,kind=kind,reason=why,source=source,assets=[dict(path=n,priorSHA256=h(original[n])if n in original else None,candidateSHA256=h(f[n]))for n in paths]))
 overlay=unpack(inputs['drop_overlay']);p=json.loads(inputs['drop_proof']);need(p['priorResource']==DROP and p['overlaySHA256']==h(inputs['drop_overlay'])and len(p['records'])==34 and set(overlay)=={r['path']for r in p['records']},'all 34 exact hold candidates')
 for r in p['records']:
  identity=r['id'];row=drop_rows[identity];old=full_rows[identity];path=r['path'];raw=overlay[path];need(h(raw)==r['candidatePNG'] and h(original[path])==r['priorPNG']==row['pngSha256']==old['iconSHA256'] and tex_info(raw)[1]==r['candidateRGBA'] and r['visualApproved'] is False,'exact drop old/new identity')
  if r['name']in DROP_REJECT:
   rejected.append(dict(identity=identity,kind='drop',reason=DROP_REJECT[r['name']],priorSHA256=h(original[path]),rejectedSHA256=h(raw)));continue
  replace(path,raw);pn,rgba,size=tex_info(raw);row.update(pngSha256=pn,rgbaSha256=rgba,size=size,historicalQualityHold=row['qualityHold'],qualityHold='Independent V1 replacement proposed; visual approval pending.',sourceStatus='new optional candidate',priorSelectedPngSHA256=r['priorPNG'],source='Dec23 handwritten alternative');old.update(iconSHA256=pn,iconRGBA=rgba,sourceArtReview=True);record(identity,'drop_sprite',[path],r['reason'],'drop_overlay')
 need(sum(r['kind']=='drop_sprite'for r in changed)==31,'31 improved drop candidates / three rejected')
 # Flat icon swaps preserve actual generated models and tint behavior; no new
 # unresolved title or model selector. Selected F027 and paid-pilot originals
 # are deliberately retained after direct visual comparison.
 for source in ('signature_icons','pilot_icons'):
  z=unpack(inputs[source]);p=json.loads(z['Proof.json'])
  for r in p['records']:
   identity=r['identity'];key=identity.split('/')[-1];row=sig_rows[identity];old=full_rows[identity];p0=row['iconFile'];candidate='review-only/inventory/'+key+'.png' if source=='signature_icons'else 'review-only/'+key+'.png';raw=z[candidate];pn,rgba,size=tex_info(raw);need(r['selectedPriorRGBA']==row['iconRGBA']==old['iconRGBA'] and row['selected'] and row['mode']=='flat' and pn==r['candidatePNG'] and rgba==r['candidateRGBA'] and row['iconFile']==row['textureFile'] and h(original[p0])==row['iconSHA256'],'exact flat review source')
   if key in SIG_REJECT:
    rejected.append(dict(identity=identity,kind='signature_icon',reason=SIG_REJECT[key],priorSHA256=h(original[p0]),rejectedSHA256=pn));continue
   need(not row['untintedLeatherIcon'],'no unreviewed tint change');replace(p0,raw);row.update(iconSHA256=pn,iconRGBA=rgba,iconSize=size,textureSHA256=pn);old.update(iconSHA256=pn,iconRGBA=rgba);record(identity,'signature_icon',[p0],r['direction'],source)
 # Mantid remains a flat pair: no invented dual-hand variant or context model
 # selection. Native single/pair geometry stays in separate review package.
 z=unpack(inputs['mantid']);p=json.loads(z['Proof.json']);identity=p['identity'];row=sig_rows[identity];old=full_rows[identity];raw=z['review-only/inventory32.png'];pn,rgba,size=tex_info(raw);need(row['mode']=='flat'and row['iconRGBA']==p['priorRGBA']and rgba==p['candidateRGBA']and pn==p['candidatePNG']and p['components']==[176,176]and row['iconFile']==row['textureFile'],'exact Mantid current flat pair');replace(row['iconFile'],raw);row.update(iconSHA256=pn,iconRGBA=rgba,iconSize=size,textureSHA256=pn);old.update(iconSHA256=pn,iconRGBA=rgba);record(identity,'signature_icon',[row['iconFile']],'Full-height two distinct mirrored curved chitin sickles; larger clear silhouettes at native slot scale; no false dual-wield selector.','mantid')
 # Create actual static neutral-carrier model for canonical F004 idle and
 # replace the existing F047 model with a genuinely distinct geometry/atlas.
 # Keep selector model path and original reference icon. Draw model not mounted.
 for source,model_key,tex_key in [('windfeather','assets/origins_windfeather_v3_review/models/item/windfeather_idle.json','assets/origins_windfeather_v3_review/textures/item/windfeather_atlas.png'),('bipolar','assets/origins_bipolar_v3_review/models/item/bipolar_fork.json','assets/origins_bipolar_v3_review/textures/item/bipolar_fork_atlas.png')]:
  z=unpack(inputs[source]);p=json.loads(z['review-only/Proof.json']);identity=p['identity'];row=sig_rows[identity];old=full_rows[identity];key=identity.split('/')[-1];native=json.loads(z[model_key]);atlas=z[tex_key];need(h(atlas)==p['atlasSHA256'] and row['selected'] and not row['untintedLeatherIcon'] and row['carrier']=='minecraft:heart_of_the_sea','exact neutral signature model candidate');need(h(z[model_key])==(p['idle']['modelSHA256']if source=='windfeather'else p['modelSHA256']),'exact original authored model bytes')
  prior=json.loads(original[row['modelFile']]);need(row['iconRGBA']==(p['selectedPriorRGBA']if source=='windfeather'else p['priorModelAtlasInventory'][2]),'exact prior selected reference icon')
  native['gui_light']=prior.get('gui_light','front');native['ambientocclusion']=prior.get('ambientocclusion',False)
  if source=='windfeather':
   need(row['mode']=='flat','exact prior flat Windfeather');tx=row['textureFile'].removesuffix('.png')+'_atlas.png';need(tx not in original,'no atlas alias');f[tx]=atlas;new_assets.add(tx);row['textureFile']=tx
  else:
   need(row['mode']=='model'and h(original[row['textureFile']])==p['priorModelAtlasInventory'][1],'existing Bipolar atlas exact');tx=row['textureFile'];replace(tx,atlas)
  ref=tx[7:tx.index('/textures/')]+':'+tx[tx.index('/textures/')+10:-4];native['textures']={'atlas':ref,'particle':ref};raw=enc(native);replace(row['modelFile'],raw);row.update(mode='model',cuboids=len(native['elements']),modelSHA256=h(raw),textureSHA256=h(atlas));record(identity,'signature_3d_model',[row['modelFile'],tx],('Static neutral-carrier idle bow; no draw predicate, stock charge or invented title. Original reference icon retained.' if source=='windfeather'else 'Curved twin-pole focus with real aperture and centered native stock poses.'),source)
 # Only display JSON changes for existing four exact models, all other native
 # geometry/UV/texture bytes and shield-blocking model unchanged.
 z=unpack(inputs['pose']);p=json.loads(z['Proof.json']);need(len(p['results'])==4,'exact four reviewed display candidates')
 for r in p['results']:
  identity=r['identity'];key=identity.split('/')[-1];row=sig_rows[identity];path=row['modelFile'];prior=json.loads(original[path]);native=json.loads(z[key+'/model.json']);need(prior['elements']==native['elements'] and prior['display'].keys()==native['display'].keys() and h(original[row['textureFile']])==h(z[key+'/atlas.png']),'exact pose geometry/atlas unchanged');contexts={k for k in prior['display']if prior['display'][k]!=native['display'][k]};need(contexts==POSE_CONTEXT[key],'only five reviewed pose contexts');prior['display']=native['display'];raw=enc(prior);replace(path,raw);row['modelSHA256']=h(raw);record(identity,'display_pose',[path],'Recenter and narrow margin on '+', '.join(sorted(contexts))+' only. Shield blocking sibling unchanged.','pose')
 # Historical reserved titles do not get new models or any alias, regardless of
 # independent Nightwatch source. Exact selectors must remain byte-identical.
 held=[dict(identity=r['identity'],label=r['label'],code=r['code'],status='unresolved_name' if r['code'] is None else 'resolved_hold_no_selector')for r in s['items']if not r['selected']]
 need(len(held)==9 and sum(x['code']is None for x in held)==4,'four unresolved / five held')
 carriers=full['actualStockCarrierFiles'];need(len(carriers)==7 and all(f[n]==original[n] for n in carriers),'all stock selector bytes exact')
 need({n for n in original if n.startswith('assets/')and f[n]!=original[n]}==expected and {n for n in f if n.startswith('assets/')and n not in original}==new_assets and len(new_assets)==1,'exact asset diff only')
 # Compute actual native 3D geometry count and UV faces on complete current
 # resource, for accurate successor manifest rather than stale historical data.
 geometry=set();uv=0;atlas_refs=set()
 for r in list(s['items'])+list(b['items']):
  if r.get('cuboids',0)<=0:continue
  geometry.add(r['modelFile'])
  if r.get('blockingFile'):geometry.add(r['blockingFile'])
  if r.get('blockingPose'):geometry.add(r['blockingPose']['file'])
 for path in geometry:
  m=json.loads(f[path]);need(m.get('elements') and m.get('textures'),'exact 3D geometry')
  for e in m['elements']:
   need(set(e['faces'])=={'north','south','east','west','up','down'},'six explicit faces')
   for face in e['faces'].values():
    u=face.get('uv');need(isinstance(u,list)and len(u)==4 and all(type(v)in (int,float)and math.isfinite(v)and 0<=v<=16 for v in u)and u[0]!=u[2]and u[1]!=u[3],'nondegenerate normalized UV');ref=face['texture'];need(ref.startswith('#')and ref[1:]in m['textures'],'exact local face texture');tx='assets/'+m['textures'][ref[1:]].replace(':','/textures/',1)+'.png';need(tx in f,'exact atlas file exists');atlas_refs.add(tx);uv+=1
 for tx in atlas_refs:
  im=Image.open(BytesIO(f[tx]));need(im.width>0 and im.height>0 and im.width&(im.width-1)==0 and im.height&(im.height-1)==0,'power-of-two atlas')
 need((len(geometry),uv,len(atlas_refs))==(111,14256,97),'exact successor geometry/UV and atlas roster')
 d.update(schema='origins/stage33-drop-inventory-review-successor/1',all136SignedTextureAndModelBytesPreserved=False,priorArchiveSHA256=DROP,independentAlternativeCount=31,retainedHoldCount=3,reviewOnly=True,mountAuthorized=False,artApproval=False)
 s.update(schema='origins/stage33-signature-native-review-successor/1',priorCombinedArchiveSHA256=GEAR,reviewOnly=True,mounted=False,artApproved=False,selectedVisualModelCount=43,selectedFlatCount=54,selectedCubeCount=1165)
 full.update(schema='origins/unified-complete-visual-review/1',sourceIconBytesPreserved=339,priorCompleteArchiveSHA256=BASE,unifiedAlternativeSource=True,uvAudit={'distinctOriginalAtlasPNGs':len(atlas_refs),'explicitNondegenerateUVFaces':uv,'geometryAndRaisedModels':len(geometry)},historicalQualityHoldsRetained=3,retainedHistoricalDropHoldIdentities=[r['identity']for r in rejected if r['kind']=='drop'],visualApproval=False,mounted=False,nativeClientVerified=False)
 need(sum(r['mode']=='model'for r in s['items']if r['selected'])==43 and sum(r['cuboids']for r in s['items']if r['selected'])==1165,'exact new native signature geometry count')
 # Keep original basic report byte-identical; other top-level receipts explicitly
 # identify the successor rather than make false claims of old asset hashes.
 f[DROPR]=enc(d);f[SIGR]=enc(s);f[FULL]=enc(full);f['pack.mcmeta']=enc({'pack':{'pack_format':34,'description':'ORIGINS V1 Art Candidate — optional OFF review, 376 existing routes'}})
 proof=dict(schema='origins/unified-visual-candidate-v1/1',version='Dec23-V1',mountAuthorized=False,mounted=False,visualApproved=False,nativePlayerObserved=False,sourcePins={k:v[1]for k,v in PINS.items()},sourceReports={n:h(original[n])for n in (DROPR,SIGR,FULL,BASIC)},sourceBasicReportUnchanged=True,existingSelectorFiles={n:h(f[n])for n in carriers},selectedRoutes=376,globalReservationPairs=381,dropAlternatives=31,unchangedDropTextures=122,signatureAlternatives=12,updatedExistingAssetFiles=len(expected),newAssetFiles=sorted(new_assets),preservedExistingAssetFiles=sum(n.startswith('assets/')for n in original)-len(expected),dataPackChanged=False,wearAssetsChanged=False,existingVisualProfileHashCompatible=False,changes=changed,rejected=rejected,held=held,unallocatedNames=[r['label']for r in held if r['code']is None],actualNativeParserPending=True)
 need(len(changes_by_id)==43 and len(changed)==43 and len(rejected)==6,'31 drop +12 signature changes, six rejected alternatives')
 f[SUCC]=enc(proof);raw=archive(f);need(raw==archive(f),'deterministic candidate');pack=out/'ORIGINS-Unified-Visual-V1-OFF.zip';pack.write_bytes(raw);manifest={**proof,'resourcePackSHA256':h(raw),'trimDataReferenceSHA256':DATA,'packFiles':len(f)};(out/'Manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n');return manifest
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source_root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(build(a.source_root,a.out),sort_keys=True))
