"""Exact official 1.21.1 JSON model codec on six late weapon item-model review geometry files."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha1,sha256
from tempfile import TemporaryDirectory
import sys,os,json,subprocess
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
MODELS={'582a400cfa4410293872c67096477a92c81a22a4e21fd798b807f14744de338b': 22, 'b093bbf0e3a6c51d160d721bbb2eebbddaf114c449ffa9fbb68dc291f9edc55e': 11, '20e40b0aa1892352a12cd50d1c318f46079baee68c23ba2a15821742f61b3f17': 11, 'f6921259c53b837da3bd1732ee8cc8b1638e3fb9bfdd7e698f0ad99e77d98634': 17, 'a315eb8482e93ffc2d315959e17d1a260198c363d1df944fe21d0e938c61db8f': 22, 'e1741124aeb3435964ef636402038ccad76556442754e718d86477a8d035fdea': 18}
def roster(paths):
 found=[(p,digest(p)) for p in paths]
 require(len(found)==6 and {h for _,h in found}==set(MODELS),'exact held model roster required')
 require(all(len(json.loads(p.read_text())['elements'])==MODELS[h] for p,h in found),'exact reviewed cuboid count')
 return found
def verify(paths,client,server,reusable_libraries,java='java'):
 found=roster(paths)
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact signed Mojang client/server bundle')
 libs=libraries(server,reusable_libraries);source=ART.parent/'qa/VanillaItemModelAudit.java'
 if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
 with TemporaryDirectory(prefix='origins-late-weapon-codec-') as t:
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
