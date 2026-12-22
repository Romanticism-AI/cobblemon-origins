"""Exact pinned Java 1.21.1 model parser on Siltbud's two OFF state candidates."""
from argparse import ArgumentParser
from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
MODELS={'656a83613b6fdda2f50784256ded486b2db94d477ec785923c018e2bf5df20a0':25,
        'f68eea5811b294b03e4b63db864a551db06c4503fb73eaf8a1cbfd87c57c416f':9}

def verify(root,client,server,libdir):
 found=[(p,digest(p)) for p in sorted(root.rglob('form.json'))]
 require(len(found)==2 and {sha for _,sha in found}==set(MODELS),'exact two state models')
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact stock client and server bundle')
 libs=libraries(server,libdir);source=HERE.parent.parent/'qa/VanillaItemModelAudit.java'
 rows=[]
 with TemporaryDirectory(prefix='origins-siltbud-node-official-') as td:
  t=Path(td);cp=os.pathsep.join([str(client.resolve()),*(str(x) for x in libs)])
  subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',cp,'-d',str(t),str(source)],cwd=t,check=True,timeout=60)
  for p,sha in found:
   require(len(json.loads(p.read_text())['elements'])==MODELS[sha],'wrong elements')
   q=subprocess.run(['java','-Xmx320m','-XX:+UseSerialGC','-cp',os.pathsep.join((str(t),cp)),'origins.qa.VanillaItemModelAudit',str(p.resolve()),str(MODELS[sha])],cwd=t,check=True,capture_output=True,text=True,timeout=60)
   receipt=q.stdout.strip();require(f'{MODELS[sha]} elements, angle and extent negatives' in receipt,'missing native parser receipt')
   rows.append({'modelSHA256':sha,'elements':MODELS[sha],'receipt':receipt})
 return {'schema':'origins/siltbud-node-stock-model-codec-off/1','clientSHA1':CLIENT,'serverSHA256':SERVER,
         'verifiedLibraries':len(libs),'modelCount':len(rows),'parsedElements':sum(r['elements'] for r in rows),'invalidAngleAndExtentRefusals':4,
         'parserSourceSHA256':digest(source),'items':rows,'mounted':False,'serverStarted':False,'clientStarted':False}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('root',type=Path);p.add_argument('client',type=Path);p.add_argument('server',type=Path);p.add_argument('libdir',type=Path);p.add_argument('out',type=Path)
 a=p.parse_args();a.out.write_text(json.dumps(verify(a.root,a.client,a.server,a.libdir),indent=2)+'\n')
