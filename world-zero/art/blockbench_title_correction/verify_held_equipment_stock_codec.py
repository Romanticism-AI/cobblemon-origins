"""Exact official 1.21.1 JSON model codec on 22 review-only held geometry files."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha1,sha256
from tempfile import TemporaryDirectory
import sys,os,json,subprocess
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
MODELS={
 'b66d9a9eab5af86b8c55f76f9890b51684c39504cfaaab562224d50e4d9c78ba':22,
 '90204e429bd0b0da2d6a1ae57fff46a193cb1724beac3a8b1601a0a3a0f8facd':21,
 '2601cadca94fe46c6c1815fece3b1e6ed78fe192abed9df727f0eabe1eeb8f97':29,
 'e3052ba83cdb3980445bf775ea75a2cc6c1502707d891a385e044da5c9caf4ff':21,
 'bf6a01a34908b07a565d7c18166fe365a291e2f8de7e861b507e34c653b2ac6d':30,
 'd85e2e0937eec76512ec37ed05482f060f851b610b1c4f63191aaa1fa4298ddc':37,
 '8d1ae79f9c99d4f345a1b2faa11cbc31a5acc519852c5ee7512d71830c0ddb00':20,
 '23e77fe6ce48aef46c87369589b3ace6009ffa515dbc39e986f928e9fdc93ae7':20,
 '3b111aaec9089afe50df8e673f02bfba0859abb98cb88009a5b38eb516c3544c':31,
 '899cd66d662265b02186b49daecf7d2e3cae3de339d23ecf8af0aab14cacafe6':25,
 'be9c381461957cde6715cbf08d2d643ab3e8c46566c8ef1c6b2a6deed087bcc0':18,
 'cbd4bfbb1a15a104554aa1974fe670982be12219688a31f4f901f7d3bf17245a':24,
 '2fde9df23b31574e8f143c0b29cd00766bf2f7a2bb591f8601c7e97207da6c00':24,
 '2ff0dcfe4022e8ade0b946e52509bb9f05cebb4d1311978c858b81e0836a0d54':19,
 'f42d0a28d905a99cb5fcc291e021e1219981750323febc299372126c6b17b368':22,
 'c2007478a3dc65483e4e6c705d2cf35df4847f8941aee45024408ceb0e34f08e':15,
 '4d02c3431ae3dcfb616123caf164e787065278537131b416b0c3c85308c2067d':17,
 '74457455cb1da0121a3ded67e6df333768cc7c770d20acbaf3e461c0d670fadd':16,
 '7768ab985438ead84f42883f804751f9805c44e412d471ac3b52ac1611bba10d':13,
 '4282091d9f351d2eb708750e04cc08f998f67d97bdbfb00bb4f2c18e39f17cd9':18,
 '5a46943bd59f336461de464e4590233669931941531426c493f02fc9285419e7':15,
 '34e9d8e4fb2fb9086c48cdf4398d09f6e78822159fc431b73815b2f888d5adc4':18,
}
def roster(paths):
 found=[(p,digest(p)) for p in paths]
 require(len(found)==22 and {h for _,h in found}==set(MODELS),'exact held model roster required')
 require(all(len(json.loads(p.read_text())['elements'])==MODELS[h] for p,h in found),'exact reviewed cuboid count')
 return found
def verify(paths,client,server,reusable_libraries,java='java'):
 found=roster(paths)
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact signed Mojang client/server bundle')
 libs=libraries(server,reusable_libraries);source=ART.parent/'qa/VanillaItemModelAudit.java'
 if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
 with TemporaryDirectory(prefix='origins-held-equipment-codec-') as t:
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
