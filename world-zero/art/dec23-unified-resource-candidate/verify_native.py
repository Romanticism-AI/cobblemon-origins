"""Actual stock Mojang client parser, 7 carrier routing, model poses, wear atlas.
Audits explicit successor counts without weakening the historic validators.
No client/GPU render, mounted profile, title issue or gameplay observation.
"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha1
from io import BytesIO
from PIL import Image
import os,sys,subprocess,json
HERE=Path(__file__).resolve().parent;ART=HERE.parent
from build import PINS,BASE,DATA,GEAR,DROP,SUCC,SIGR,FULL,DROPR,BASIC,h,need,unpack,archive,enc
sys.path.insert(0,str(ART/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries
sys.path.insert(0,str(ART/'nightwatch-longbow-identity-v3'))
from verify import corners,project
INDEX='601f5b636d2ca7e01432b31f5675c71e67d5096d90da38ed42140e6e0ca86e7e';PILOT='2261fdd85142944a86c70bdad3aa649113f8ff0f557adfbcce20a3418c27de0a'
# Six current model poses independently reparsed from actual packed candidate.
POSES={'windfeather_bow':(8,8,8),'bipolar_fork':(8,3.9,8),'boulder_mace':(8,8,8),'topknot_pendant':(8,8,8),'mindcrest_staff':(8,8,8),'riverhull_shield':(8,8,8)}
def scoped_source(root):
 old_sig=ART/'stage33_signature_native_carrier_review/NativeSignatureCarrierAudit.java';old_full=ART/'stage33_complete_inventory_review/CompleteInventoryAudit.java';a=old_sig.read_text();b=old_full.read_text()
 # Explicit isolated successor only. Keep original legacy assertions untouched.
 x='need(models==42&&flat==55&&cubes==1075&&untinted==18&&raised==5&&held==9,"exact selected scope");';need(a.count(x)==1,'historical exact native selected count guard')
 a=a.replace('NativeSignatureCarrierAudit','UnifiedSignatureCarrierAudit').replace(x,'need(doc.get("schema").getAsString().equals("origins/stage33-signature-native-review-successor/1")&&models==43&&flat==54&&cubes==1165&&untinted==18&&raised==5&&held==9,"exact V1 selected scope");')
 b=b.replace('CompleteInventoryAudit','UnifiedCompleteInventoryAudit').replace('NativeSignatureCarrierAudit','UnifiedSignatureCarrierAudit');x='need(full.get("selectedInventoryRoutes")';need(b.count(x)==1,'historical complete roster guard');b=b.replace(x,'need(full.get("schema").getAsString().equals("origins/unified-complete-visual-review/1")&&full.get("unifiedAlternativeSource").getAsBoolean(),"explicit V1 successor only");\n   '+x)
 p=root/'UnifiedSignatureCarrierAudit.java';p.write_text(a);q=root/'UnifiedCompleteInventoryAudit.java';q.write_text(b);return [p,q],{old_sig.name:h(old_sig.read_bytes()),old_full.name:h(old_full.read_bytes())}
def run(root,pack,client,server,libdir,data,index,pilot,out,java='java'):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT and h(server.read_bytes())==SERVER and h(data.read_bytes())==DATA and h(index.read_bytes())==INDEX and h(pilot.read_bytes())==PILOT,'exact official/paired immutable wearable inputs')
 p=unpack(pack.read_bytes());doc=json.loads(p[SUCC]);outer=json.loads((out/'Manifest.json').read_text());need(outer['resourcePackSHA256']==h(pack.read_bytes()) and doc['sourcePins']['base']==BASE and doc['sourcePins']['drop']==DROP and doc['sourcePins']['equipment']==GEAR and not doc['mounted'],'exact optional V1 output/manifest')
 base=unpack((root/'historical-visual-rebuilt/ORIGINS-Complete376-Resource-OFF.zip').read_bytes());need(h((root/'historical-visual-rebuilt/ORIGINS-Complete376-Resource-OFF.zip').read_bytes())==BASE,'exact base');need(all(base[n]==p[n]and h(p[n])==pin for n,pin in doc['existingSelectorFiles'].items()),'seven exact stock selector bytes')
 libs=libraries(server,libdir);cp=os.pathsep.join([str(client.resolve()),*(str(x)for x in libs)]);receipts={};poses={};neg={}
 with TemporaryDirectory(prefix='origins-unified-visual-v1')as t:
  d=Path(t);sources,old_hash=scoped_source(d);sources.extend([ART/'stage33_complete_inventory_review/CombinedWearAtlasAudit.java',ART/'stage33_complete_inventory_review/CombinedWearRegistryAudit.java',ART/'nightwatch-longbow-identity-v3/NightwatchPoseAudit.java']);hashes={s.name:h(s.read_bytes())for s in sources};subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(d),*map(str,sources)],cwd=d,check=True,timeout=80);classpath=os.pathsep.join([str(d),cp])
  def native(cls,paths,check=True):return subprocess.run([java,'-Xmx1000m','-XX:+UseSerialGC','-cp',classpath,'origins.qa.'+cls,*(str(x.resolve())if isinstance(x,Path)else str(x)for x in paths)],cwd=d,capture_output=True,text=True,timeout=140,check=check)
  for label,cls,args,expect in [('inventory','UnifiedCompleteInventoryAudit',[pack,client],'10,668 native cross-carrier threshold/fallback checks'),('wearAtlas','CombinedWearAtlasAudit',[pack,client],'94 exact palette permutations / 192512 pixels'),('wearRegistry','CombinedWearRegistryAudit',[pack,client,data,index,pilot],'38 exact validated ItemStack component round trips twice')]:
   res=native(cls,args).stdout.strip();need(expect in res,'expected real stock receipt '+label);receipts[label]=res
  rows={r['identity'].split('/')[-1]:r for r in json.loads(p[SIGR])['items']if r['selected']}
  oldrows={r['identity'].split('/')[-1]:r for r in json.loads(base[SIGR])['items']if r['selected']}
  for key,grip in POSES.items():
   r=rows[key];m=json.loads(p[r['modelFile']]);j=d/(key+'.json');j.write_bytes(p[r['modelFile']]);n=d/(key+'-pose.json');res=native('NightwatchPoseAudit',[j,n,*grip]).stdout.strip();v=json.loads(n.read_text());need(v['elements']==r['cuboids']and v['faces']==r['cuboids']*6 and set(v['nativePoseMatricesColumnMajor'])==set(m['display']),'actual packed model UV/pose receipt')
   bounds={}
   for ctx in ('gui','fixed'):
    points=[project(v['nativePoseMatricesColumnMajor'][ctx],pt)for e in m['elements']for pt in corners(e)];xy=[[min(pt[i]for pt in points),max(pt[i]for pt in points)]for i in range(2)];margin=.5-max(abs(x)for pair in xy for x in pair);need(margin>0,'actual stock normalized display unclipped '+key+' '+ctx);bounds[ctx]={'bounds':xy,'margin':margin}
   # All modified pose matrices exactly match independently reviewed source
   # geometry/display; only actual resource texture namespace was redirected.
   if key in ('windfeather_bow','bipolar_fork'):
    independent=root/('dec23-windfeather-v3d-OFF/idle-Native-Pose.json'if key=='windfeather_bow'else 'dec23-bipolar-v3-OFF/Native-Pose.json')
    src='windfeather'if key=='windfeather_bow'else 'bipolar';raw=(root/PINS[src][0]).read_bytes();need(h(raw)==PINS[src][1],'exact independent model source archive');ref=json.loads(unpack(raw)['review-only/Proof.json']);pin=ref['idle']['nativeMatricesSHA256']if src=='windfeather'else ref['actualNativePoseSHA256'];need(h(independent.read_bytes())==pin,'exact original independent pose receipt');q=json.loads(independent.read_text());need(q['nativePoseMatricesColumnMajor']==v['nativePoseMatricesColumnMajor'],'actual packed model preserves independent reviewed native stock poses')
   else:
    raw=(root/PINS['pose'][0]).read_bytes();need(h(raw)==PINS['pose'][1],'exact independent pose source archive');q=unpack(raw);expected=json.loads(q[key+'/Native-Pose.json']);need(expected['nativePoseMatricesColumnMajor']==v['nativePoseMatricesColumnMajor'],'exact independently reviewed new stock poses')
   poses[key]={'modelSHA256':h(p[r['modelFile']]),'nativePoseSHA256':h(n.read_bytes()),'cubes':v['elements'],'faces':v['faces'],'stockMatrices':len(v['nativePoseMatricesColumnMajor']),'bounds':bounds,'receipt':res}
   (out/(key+'-Native-Pose.json')).write_bytes(n.read_bytes())
  # Mutate actual packed models/selector/pixels, then exercise native rejection.
  for case in ('wrong_selector','invalid_angle','changed_pixel'):
   cp2=dict(p);sig=json.loads(cp2[SIGR]);drop=json.loads(cp2[DROPR]);target=next(r for r in sig['items']if r['identity'].endswith('/bipolar_fork'))
   if case=='wrong_selector':
    n='assets/minecraft/models/item/prismarine_crystals.json';m=json.loads(cp2[n]);m['overrides'][0]['predicate']['custom_model_data']+=1;cp2[n]=enc(m);expect='exact native route'
   elif case=='invalid_angle':
    n=target['modelFile'];m=json.loads(cp2[n]);m['elements'][0]['rotation']={'origin':[8,8,8],'axis':'z','angle':30,'rescale':False};cp2[n]=enc(m);target['modelSHA256']=h(cp2[n]);cp2[SIGR]=enc(sig);expect='JsonParseException'
   else:
    r=next(r for r in drop['items']if r['identity']=='origins:drop_f028_scentstone_nodule');n='assets/'+r['modelPath'].replace(':','/textures/')+'.png';im=Image.open(BytesIO(cp2[n])).convert('RGBA');xy=next((x,y)for y in range(im.height)for x in range(im.width)if im.getpixel((x,y))[-1]);old=im.getpixel(xy);im.putpixel(xy,((old[0]+1)%256,*old[1:]));tmp=BytesIO();im.save(tmp,'PNG');cp2[n]=tmp.getvalue();r['pngSha256']=h(cp2[n]);cp2[DROPR]=enc(drop);expect='exact drop native pixel bytes'
   bad=d/(case+'.zip');bad.write_bytes(archive(cp2));res=native('UnifiedCompleteInventoryAudit',[bad,client],check=False);need(res.returncode!=0 and expect in res.stderr,'actual native adversarial refusal '+case+' '+res.stderr[-500:]);neg[case]=expect
 proof=dict(schema='origins/unified-visual-v1-native-stock-review/1',resourcePackSHA256=h(pack.read_bytes()),trimDataSHA256=DATA,clientSHA1=CLIENT,serverSHA256=SERVER,verifiedLibraries=len(libs),sourceAuditSHA256=old_hash,successorAuditSHA256=hashes,nativeInventoryRoutes=376,nativeGlobalReservations=381,nativeCarrierCount=7,nativeCrossCarrierThresholdChecks=10668,nativeSignature3D=43,nativeSignatureFlat=54,nativeSignatureCubes=1165,exactDropPixelHashes=153,exactNativePoseModels=poses,wearStackProbes=38,wearPalettePermutations=94,negativeCases=neg,officialReceipts=receipts,clientWindowObserved=False,serverStarted=False,nativePlayerObserved=False,visualApproved=False,mounted=False)
 native_path=out/'Native-Proof.json';native_path.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 outer.update(actualNativeParserPending=False,nativeStockParserPassed=True,nativeStockProofSHA256=h(native_path.read_bytes()),nativePlayerObserved=False,visualApproved=False)
 (out/'Manifest.json').write_text(json.dumps(outer,indent=2,sort_keys=True)+'\n');return proof
if __name__=='__main__':
 a=ArgumentParser();
 for n in ('root','pack','client','server','libdir','data','index','pilot','out'):a.add_argument(n,type=Path)
 a.add_argument('--java',default='java');p=a.parse_args();print(json.dumps(run(**vars(p)),sort_keys=True))
