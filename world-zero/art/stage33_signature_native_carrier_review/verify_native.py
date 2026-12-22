"""Native stock parser and actual predicate model route proof, offline only."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha1
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
PACKS={'525eb61790fce46d1424906dfb5cfb394c7e173ac67d56c3652622dc5cf9a1a4':(0,2448),'c2d4b3b356d9426ac056c9bf602fb4efd957bbe3cb5f5fb55b5a45acf92dc4f9':(126,5472)}
def verify(pack,client,server,libdir,java='java'):
 p=digest(pack);require(p in PACKS and sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact historical review and native stock inputs');base,cases=PACKS[p];libs=libraries(server,libdir);source=HERE/'NativeSignatureCarrierAudit.java'
 with TemporaryDirectory(prefix='origins-sig-carrier-codec-') as t:
  root=Path(t);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-cp',cp,'-d',str(root),str(source)],cwd=root,check=True,timeout=60)
  v=subprocess.run([java,'-Xmx800m','-cp',os.pathsep.join([str(root),cp]),'origins.qa.NativeSignatureCarrierAudit',str(pack.resolve()),str(client.resolve())],cwd=root,check=True,capture_output=True,text=True,timeout=80).stdout.strip()
  require(f'42 signature 3D, 55 signature flat, 1075 cuboids, 18 tint-safe flat leather, 5 raised shields, 9 held/unallocated, {base} unchanged basic source models, 6 stock carriers, {cases} native threshold and cross-carrier fallback cases' in v,'native complete receipt')
 return {'schema':'origins/signature-native-carrier-stock-codec/1','packSHA256':p,'clientSHA1':CLIENT,'serverSHA256':SERVER,'sourceSHA256':digest(source),'verifiedLibraries':len(libs),'signatureModels':97,'preservedBasicModels':base,'nativeCarrierCount':6,'nativeCaseCount':cases,'nativeClientStarted':False,'nativeServerStarted':False,'nativeClientVisualVerified':False,'mounted':False,'officialReceipt':v}
if __name__=='__main__':
 p=ArgumentParser();
 for k in ('pack','client','server','libdir','out'):p.add_argument(k,type=Path)
 a=p.parse_args();a.out.write_text(json.dumps(verify(a.pack,a.client,a.server,a.libdir),indent=2)+'\n')
