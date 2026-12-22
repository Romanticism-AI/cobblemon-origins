"""Official Java 1.21.1 model parser on one exact OFF curved Rootweave geometry candidate."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
MODEL='580b56024fccba967841509b2bbe8e80817d73de80bdb4d9f69bd7b84f58da48'
COUNT=32

def verify(model,client,server,libdir,java='java'):
 require(digest(model)==MODEL and len(json.loads(model.read_text())['elements'])==COUNT,'exact reviewed model only')
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact stock inputs')
 libs=libraries(server,libdir);source=HERE.parent.parent/'qa/VanillaItemModelAudit.java'
 with TemporaryDirectory(prefix='origins-curved-rootweave-stock-') as td:
  root=Path(td);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',cp,'-d',str(root),str(source)],cwd=root,check=True,timeout=60)
  q=subprocess.run([java,'-Xmx320m','-XX:+UseSerialGC','-cp',os.pathsep.join((str(root),cp)),'origins.qa.VanillaItemModelAudit',str(model.resolve()),str(COUNT)],cwd=root,check=True,capture_output=True,text=True,timeout=60)
  receipt=q.stdout.strip();require(f'{COUNT} elements, angle and extent negatives' in receipt,'unexpected parser outcome')
 return {'schema':'origins/rootweave-curved-stock-codec/1','modelSHA256':MODEL,'clientSHA1':CLIENT,'serverSHA256':SERVER,
  'parsedElements':COUNT,'negativeRefusals':2,'verifiedLibraries':len(libs),'parserSourceSHA256':digest(source),
  'officialReceipt':receipt,'nativeClientObserved':False,'serverStarted':False,'clientStarted':False,'mounted':False}

if __name__=='__main__':
 p=ArgumentParser();p.add_argument('model',type=Path);p.add_argument('client',type=Path);p.add_argument('server',type=Path);p.add_argument('libdir',type=Path);p.add_argument('out',type=Path)
 a=p.parse_args();a.out.write_text(json.dumps(verify(a.model,a.client,a.server,a.libdir),indent=2)+'\n')
