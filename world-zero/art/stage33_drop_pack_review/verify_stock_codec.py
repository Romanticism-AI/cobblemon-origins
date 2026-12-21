"""Verify official Mojang signatures, then exact parsed native predicates/models/PNG pixels.
Adversarial changed selector, missing texture, or corrupt raw RGBA cannot pass."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha1,sha256
import sys,os,json,subprocess
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
PIN='b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137'
def verify(pack,client,server,libdir,java='java'):
 require(digest(pack)==PIN and sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact pinned pack and Mojang bytes')
 libs=libraries(server,libdir);source=HERE/'Stage33DropArtModelAudit.java';cp=os.pathsep.join([str(client.resolve()),*(str(p) for p in libs)])
 def run(path):
  return subprocess.run([java,'-cp',cp,str(source),str(path),str(client)],capture_output=True,text=True,timeout=60)
 ok=run(pack);require(ok.returncode==0 and '155 flat models, 306 exact ordered native predicate thresholds' in ok.stdout,'native parser rejected expected pack')
 with ZipFile(pack) as z:files={n:z.read(n) for n in z.namelist()}
 carrier='assets/minecraft/models/item/prismarine_crystals.json';tex=next(n for n in files if n.endswith('.png'))
 cases={}
 with TemporaryDirectory(prefix='origins-stage33-drop-parser-') as t:
  for case in ('selector','missing_texture','changed_rgba'):
   f=dict(files)
   if case=='selector':
    d=json.loads(f[carrier]);d['overrides'][0]['predicate']['custom_model_data']+=1;f[carrier]=json.dumps(d).encode()
   elif case=='missing_texture':f.pop(tex)
   else:
    from PIL import Image
    from io import BytesIO
    im=Image.open(BytesIO(f[tex])).convert('RGBA');x,y=next((x,y) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))[3])
    q=im.getpixel((x,y));im.putpixel((x,y),((q[0]+1)%256,*q[1:]));b=BytesIO();im.save(b,'PNG');f[tex]=b.getvalue()
   p=Path(t)/(case+'.zip')
   with ZipFile(p,'w') as z:
    for n,v in f.items():z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
   rejected=run(p);need={'selector':'native code exact integer unique','missing_texture':'texture exists','changed_rgba':'native ImageIO exact RGBA hash'}[case]
   require(rejected.returncode!=0 and need in rejected.stderr,'native adversarial rejection mismatch '+case)
   cases[case]=need
 return {'reviewOnly':True,'mountAuthorized':False,'clientStarted':False,'serverStarted':False,'nativeDisplayObserved':False,'artApproved':False,'nativeIssuanceObserved':False,'packSHA256':PIN,'clientSHA1':CLIENT,'serverSHA256':SERVER,'verifiedReusableLibraries':len(libs),'parserSourceSHA256':digest(source),'modelsParsed':155,'exactOrderedNativeThresholds':306,'exactImageIORgbaHashes':153,'native16':150,'native32':3,'negativeCases':cases,'receipt':ok.stdout.strip()}
if __name__=='__main__':
 p=ArgumentParser()
 for name in ('pack','client','server','libdir','out'):p.add_argument(name,type=Path)
 p.add_argument('--java',default='java');a=p.parse_args();a.out.write_text(json.dumps(verify(a.pack,a.client,a.server,a.libdir,a.java),indent=2)+'\n')
