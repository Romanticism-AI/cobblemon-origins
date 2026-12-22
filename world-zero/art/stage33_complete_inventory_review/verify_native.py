"""Exact stock Java visual transport, merged item models, trim atlas/registry; offline only."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha1
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
ITEM='f6a3a4c566ae25a41c1c49915b0bc95b42f6f28d529f84e27634f4fdb0c81e50';FULL='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30';DATA='211ad7d0309997b54c09cc9b4aac9ff2c1976ccc2744fbf9c0e5ccb1aae729e1';INDEX='601f5b636d2ca7e01432b31f5675c71e67d5096d90da38ed42140e6e0ca86e7e';PILOT='2261fdd85142944a86c70bdad3aa649113f8ff0f557adfbcce20a3418c27de0a'
def verify(pack,client,server,libdir,data=None,index=None,pilot=None,java='java'):
 h=digest(pack);require(h in (ITEM,FULL) and sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact stock/full review inputs');wear=h==FULL
 require((wear and data and index and pilot and digest(data)==DATA and digest(index)==INDEX and digest(pilot)==PILOT) or (not wear and not any((data,index,pilot))),'exact separate combined wear proof scope')
 libs=libraries(server,libdir);sources=[HERE.parent/'stage33_signature_native_carrier_review/NativeSignatureCarrierAudit.java',HERE/'CompleteInventoryAudit.java',HERE/'CombinedWearAtlasAudit.java',HERE/'CombinedWearRegistryAudit.java'];out={}
 with TemporaryDirectory(prefix='origins-complete-visual-native-') as t:
  root=Path(t);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-cp',cp,'-d',str(root),*(str(s) for s in sources)],cwd=root,check=True,timeout=80)
  tasks=[('inventory','CompleteInventoryAudit',[pack,client],'10,668 native cross-carrier threshold/fallback checks')]
  if wear:tasks.extend([('atlas','CombinedWearAtlasAudit',[pack,client],'94 exact palette permutations / 192512 pixels'),('registry','CombinedWearRegistryAudit',[pack,client,data,index,pilot],'38 exact validated ItemStack component round trips twice, 76 registered trim sprite path checks')])
  for k,cls,paths,expected in tasks:
   q=subprocess.run([java,'-Xmx1000m','-XX:+UseSerialGC','-cp',os.pathsep.join([str(root),cp]),'origins.qa.'+cls,*(str(p.resolve())for p in paths)],cwd=root,check=True,capture_output=True,text=True,timeout=140).stdout.strip();require(expected in q,'native '+k+' complete receipt');out[k]=q
 return {'schema':'origins/complete-visual-stock-codec/1','packSHA256':h,'combinedDataSHA256':DATA if wear else None,'clientSHA1':CLIENT,'serverSHA256':SERVER,'sourcesSHA256':{s.name:digest(s)for s in sources},'verifiedLibraries':len(libs),'nativeInventoryRoutes':376,'globalPairs':381,'nativeCarriers':7,'nativeGlobalThresholdCases':10668,'nativeWearStackProbes':38 if wear else 0,'nativePalettePermutations':94 if wear else 0,'nativeClientStarted':False,'nativeServerStarted':False,'nativeClientVisualVerified':False,'mounted':False,'officialReceipts':out}
if __name__=='__main__':
 p=ArgumentParser();
 for k in ('pack','client','server','libdir','out'):p.add_argument(k,type=Path)
 for k in ('data','index','pilot'):p.add_argument('--'+k,type=Path)
 a=p.parse_args();a.out.write_text(json.dumps(verify(a.pack,a.client,a.server,a.libdir,a.data,a.index,a.pilot),indent=2)+'\n')
