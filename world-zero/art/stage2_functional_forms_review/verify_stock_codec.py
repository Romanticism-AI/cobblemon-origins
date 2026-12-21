"""Exact official 1.21.1 JSON model codec on three Stage II functional relic review geometry files."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha1,sha256
from tempfile import TemporaryDirectory
import sys,os,json,subprocess
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
MODELS={'35dfd5ce58297b899a43cb6cd0c6398bfe1cd929f959511192960d765ed741e2': 35, '70f2c5baa079d6c6d04d6fb85331955f9fc4c391be991052381b0092332136e5': 32, 'd9060f3eede687d00a3974cf6c363fcc386e4f1a709c435e412b2a1f6a9f5deb': 44}
def roster(paths):
 found=[(p,digest(p)) for p in paths]
 require(len(found)==3 and {h for _,h in found}==set(MODELS),'exact held model roster required')
 require(all(len(json.loads(p.read_text())['elements'])==MODELS[h] for p,h in found),'exact reviewed cuboid count')
 return found
def verify(paths,client,server,reusable_libraries,java='java'):
 found=roster(paths)
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact signed Mojang client/server bundle')
 libs=libraries(server,reusable_libraries);source=ART.parent/'qa/VanillaItemModelAudit.java'
 if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
 with TemporaryDirectory(prefix='origins-stage2-functional-relic-codec-') as t:
  root=Path(t);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',cp,'-d',str(root),str(source)],cwd=root,check=True,timeout=60)
  rows=[]
  for p,h in found:
   q=subprocess.run([java,'-Xmx512m','-cp',os.pathsep.join((str(root),cp)),'origins.qa.VanillaItemModelAudit',str(p.resolve()),str(MODELS[h])],cwd=root,check=True,capture_output=True,text=True,timeout=60)
   receipt=q.stdout.strip();require(f'{MODELS[h]} elements, angle and extent negatives' in receipt,'unexpected native parser receipt')
   rows.append({'modelSHA256':h,'parsedElements':MODELS[h],'receipt':receipt})
 return {'reviewOnly':True,'nativeClientObserved':False,'serverStarted':False,'clientStarted':False,'mountAuthorized':False,'visualOrSlotApprovalClaimed':False,
         'clientSHA1':CLIENT,'serverSHA256':SERVER,'verifiedReusableLibraries':len(libs),'parserSourceSHA256':digest(source),'parsedModels':len(rows),'parsedElements':sum(r['parsedElements'] for r in rows),'invalidAngleAndExtentRefusals':len(rows)*2,'items':rows}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('client',type=Path);p.add_argument('server',type=Path);p.add_argument('readOnlyLibraryDir',type=Path);p.add_argument('out',type=Path);p.add_argument('models',type=Path,nargs='+');p.add_argument('--java',default='java');a=p.parse_args();a.out.write_text(json.dumps(verify(a.models,a.client,a.server,a.readOnlyLibraryDir,a.java),indent=2)+'\n')
