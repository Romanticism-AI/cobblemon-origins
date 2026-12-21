"""Exact official 1.21.1 client JSON parser over six review shell models; no native runtime."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,subprocess,re
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
SERVER='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
MODELS={
 '91136fc82a8e2dc0aa676b6e7d9b46149588a78e7617bac5341b1f058014e250':5,
 'bfb124bd12b973d7116ba2a3a3a323f1bbf8d4f3623fe02d30961186dabe9db5':3,
 '646d8b0e6b8e40bf8e2b33b5718c53731f3c42a2a55aefae3e99b9226845789f':3,
 '03dee25606830c91b99afb44f8eefe79b7017bc8d37f891921306bce78eee4f6':2,
 '4d9b38343a211fdab4b930076ccbc1b537496fd7050437cf8c464aeffc924966':3,
 '46dac1ab6a02069b1372f6d43852b9b1042f0fbdcdadb0ac1dce55a22d55a210':2
}
JAR=re.compile(r'META-INF/libraries/[a-zA-Z0-9_.+/-]+\.jar\Z')
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def model_roster(roots):
 found=[(p,digest(p)) for r in roots for p in sorted(r.rglob('assets/*/models/item/*.json'))]
 require(len(found)==6 and {h for p,h in found}==set(MODELS),'exact model roster changed or duplicate')
 require(all(len(json.loads(p.read_text())['elements'])==MODELS[h] for p,h in found),'exact element counts')
 return found
def libraries(server,path):
 out=[]
 with ZipFile(server) as z:
  names=[n for n in z.namelist() if JAR.fullmatch(n)]
  require(len(names)==30 and len({Path(n).name for n in names})==30,'exact Mojang server bundle library roster')
  for n in names:
   p=path/Path(n).name
   require(p.is_file() and sha256(p.read_bytes()).digest()==sha256(z.read(n)).digest(),'read-only library bytes mismatch '+p.name)
   out.append(p.resolve())
 return out
def verify(roots,client,server,reusable_libraries,java='java'):
 found=model_roster(roots)
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact Mojang 1.21.1 signed client/server bundle required')
 libs=libraries(server,reusable_libraries)
 if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
 source=ROOT/'qa/VanillaItemModelAudit.java';require(source.is_file(),'shared official parser harness')
 with TemporaryDirectory(prefix='origins-node-shell-codec-') as t:
  root=Path(t)
  cp=os.pathsep.join([str(client.resolve()),*(str(p) for p in libs)])
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',cp,'-d',str(root),str(source)],cwd=root,check=True,timeout=60)
  rows=[]
  for p,h in found:
   q=subprocess.run([java,'-Xmx512m','-cp',os.pathsep.join((str(root),cp)),'origins.qa.VanillaItemModelAudit',str(p.resolve()),str(MODELS[h])],cwd=root,check=True,capture_output=True,text=True,timeout=60)
   receipt=q.stdout.strip();require(f'{MODELS[h]} elements, angle and extent negatives' in receipt,'unexpected official parser receipt')
   rows.append({'modelSHA256':h,'parsedElements':MODELS[h],'officialReceipt':receipt})
 return {'reviewOnly':True,'nativeClientObserved':False,'serverStarted':False,'clientStarted':False,'nativePlacementProved':False,'collisionProved':False,'clientSHA1':CLIENT,'serverSHA256':SERVER,
 'readOnlyVerifiedLibraryCount':len(libs),'parserSourceSHA256':digest(source),'parsedModels':len(rows),'parsedElements':sum(x['parsedElements'] for x in rows),'invalidAngleAndExtentRefusals':len(rows)*2,'items':rows}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('shellRoot',type=Path);p.add_argument('contextRoot',type=Path);p.add_argument('client',type=Path);p.add_argument('server',type=Path);p.add_argument('readOnlyLibraryDir',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java')
 a=p.parse_args();a.out.write_text(json.dumps(verify((a.shellRoot,a.contextRoot),a.client,a.server,a.readOnlyLibraryDir,a.java),indent=2)+'\n')
