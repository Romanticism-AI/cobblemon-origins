"""Offline Mojang 1.21.1 parser, no client/server bootstrap or mount."""
from argparse import ArgumentParser
from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest

def verify(modelroot,client,server,libdir,java='java'):
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact stock inputs')
 p=json.loads((modelroot/'Review-Only.json').read_text());require(len(p['models'])==9 and not p['mounted'],'exact nine review bows')
 libs=libraries(server,libdir);source=HERE.parent.parent/'qa/VanillaItemModelAudit.java';out={}
 with TemporaryDirectory(prefix='origins-hunter-draw-stock-') as td:
  root=Path(td);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',cp,'-d',str(root),str(source)],cwd=root,check=True,timeout=60)
  for id_,row in p['models'].items():
   for variant,s in row['variants'].items():
    slug=id_.split('/')[1]+'_'+variant;file=modelroot/slug/(slug+'.json');n=s['namedCuboids']
    require(digest(file)==s['files'][file.name] and len(json.loads(file.read_text())['elements'])==n,'exact review bytes')
    q=subprocess.run([java,'-Xmx320m','-XX:+UseSerialGC','-cp',os.pathsep.join((str(root),cp)),'origins.qa.VanillaItemModelAudit',str(file.resolve()),str(n)],cwd=root,check=True,capture_output=True,text=True,timeout=60)
    receipt=q.stdout.strip();require(f'{n} elements, angle and extent negatives' in receipt,'parser outcome')
    out[id_+'/'+variant]={'modelSHA256':digest(file),'elements':n,'negativeRefusals':2,'officialReceipt':receipt}
 return {'schema':'origins/regional-hunter-draw-stock-codec/1','clientSHA1':CLIENT,'serverSHA256':SERVER,'verifiedLibraries':len(libs),'models':out,'parserSourceSHA256':digest(source),'nativeClientVerified':False,'serverStarted':False,'clientStarted':False,'mounted':False}
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('modelroot','client','server','libdir','out'):p.add_argument(k,type=Path)
 a=p.parse_args();a.out.write_text(json.dumps(verify(a.modelroot,a.client,a.server,a.libdir),indent=2)+'\n')
