"""Verify exact signed Java client and library bytes; native parser and adversarial model/threshold/pixel checks."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha1,sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import sys,os,subprocess,json
from io import BytesIO
from PIL import Image
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
PIN='5e5d49500d44b6abe4a1091b6c5e4b05bde6afd711eae2726b37fa5a893fba87'
def verify(pack,client,server,libdir,java='java'):
 require(digest(pack)==PIN and sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact fixture and official pins')
 libs=libraries(server,libdir);src=HERE/'Stage33SignatureItemModelAudit.java';cp=os.pathsep.join([str(client.resolve()),*(str(x) for x in libs)])
 def run(p):return subprocess.run([java,'-cp',cp,str(src),str(p),str(client)],capture_output=True,text=True,timeout=60)
 original=run(pack);require(original.returncode==0 and '1075 cuboids, 194 decoded thresholds/paths' in original.stdout,'native codec refused exact candidate')
 with ZipFile(pack) as z:files={n:z.read(n) for n in z.namelist()}
 mf='origins-stage33-signature-review.json';carrier='assets/minecraft/models/item/heart_of_the_sea.json';cases={}
 with TemporaryDirectory(prefix='origins-signature-native-negative-') as t:
  for kind in ('wrong_code','invalid_native_angle','changed_inventory_pixel'):
   f=dict(files);d=json.loads(f[mf])
   if kind=='wrong_code':
    v=json.loads(f[carrier]);v['overrides'][0]['predicate']['custom_model_data']+=1;f[carrier]=json.dumps(v).encode();reason='exact native threshold uniqueness'
   elif kind=='invalid_native_angle':
    x=next(r for r in d['items'] if r['mode']=='model');ref=x['prospectiveModel'].split(':',1)[1];path='assets/origins_signature_design/models/'+ref+'.json';j=json.loads(f[path])
    j['elements'][0]['rotation']={'axis':'z','angle':30,'origin':[8,8,8]};f[path]=json.dumps(j).encode();x['candidateModelSHA256']=sha256(f[path]).hexdigest();f[mf]=json.dumps(d).encode();reason='JsonParseException'
   else:
    x=next(r for r in d['items'] if r['mode']=='flat');ref=x['prospectiveModel'].split(':',1)[1];path='assets/origins_signature_design/textures/'+ref+'.png';im=Image.open(BytesIO(f[path])).convert('RGBA')
    a,b=next((a,b) for b in range(im.height) for a in range(im.width) if im.getpixel((a,b))[3]);col=im.getpixel((a,b));im.putpixel((a,b),((col[0]+1)%256,*col[1:]));buf=BytesIO();im.save(buf,'PNG');f[path]=buf.getvalue();x['inventoryPNG']=sha256(f[path]).hexdigest();f[mf]=json.dumps(d).encode();reason='native inventory RGBA'
   p=Path(t)/(kind+'.zip')
   with ZipFile(p,'w') as z:
    for n,v in f.items():z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
   q=run(p);require(q.returncode!=0 and reason in q.stderr,'native negative mismatch: '+kind);cases[kind]=reason
 return {'reviewOnly':True,'nativeClientObserved':False,'clientStarted':False,'serverStarted':False,'equipOrWornProof':False,'mounted':False,'packSHA256':PIN,'clientSHA1':CLIENT,'serverSHA256':SERVER,'verifiedReusableLibraries':len(libs),'parserSourceSHA256':digest(src),'nativeModels':99,'cuboids':1075,'nativeThresholds':194,'images':143,'negativeCases':cases,'receipt':original.stdout.strip()}
if __name__=='__main__':
 p=ArgumentParser()
 for n in ('pack','client','server','libdir','out'):p.add_argument(n,type=Path)
 p.add_argument('--java',default='java');a=p.parse_args();a.out.write_text(json.dumps(verify(a.pack,a.client,a.server,a.libdir,a.java),indent=2)+'\n')
