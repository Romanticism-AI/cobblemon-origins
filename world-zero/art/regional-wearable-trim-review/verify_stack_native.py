"""Actual in-memory frozen registries plus validated 1.21.1 ItemStack codec, offline only."""
from argparse import ArgumentParser
from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
REVIEW='be38ea678a412c08cd105bdea0cc569c57c58ade98fc5ecc99cf8782be01eea4'
def verify(review,client,server,libdir,java='java'):
 require(digest(review)==REVIEW and sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact stock inputs and reviewed archive')
 libs=libraries(server,libdir);source=HERE/'VanillaWearableStackAudit.java'
 with TemporaryDirectory(prefix='origins-native-wear-stack-') as t:
  root=Path(t);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',cp,'-d',str(root),str(source)],cwd=root,check=True,timeout=80)
  q=subprocess.run([java,'-Xmx1000m','-XX:+UseSerialGC','-cp',os.pathsep.join((str(root),cp)),'origins.qa.VanillaWearableStackAudit',str(review.resolve()),str(client.resolve())],cwd=root,check=True,capture_output=True,text=True,timeout=140)
  receipt=q.stdout.strip();require('18 vanilla plus 9 custom and 10 stock materials, 36 exact validated ItemStack component round trips twice, 72 registered trim sprite path checks, 72 negative unknown pattern controls' in receipt,'native receipt')
 return {'schema':'origins/regional-wearable-stack-native-codec/1','clientSHA1':CLIENT,'serverSHA256':SERVER,'reviewZipSHA256':REVIEW,'sourceSHA256':digest(source),'verifiedLibraries':len(libs),'offlineFrozenVanillaPatternCount':18,'offlineFrozenCustomPatternCount':9,'offlineFrozenStockMaterialCount':10,'nativeValidatedItemStackRoundTripCount':36,'secondRoundTripCount':36,'registeredTrimSpritePathsChecked':72,'negativeUnknownPatternControls':72,'nativeRegistryBootstrapOnly':True,'registryMountedInWorld':False,'nativeClientStarted':False,'nativeServerStarted':False,'networkOpened':False,'GPUOpened':False,'nativeClientVisualVerified':False,'nativeInventoryMutated':False,'officialReceipt':receipt}
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('review','client','server','libdir','out'):p.add_argument(k,type=Path)
 a=p.parse_args();a.out.write_text(json.dumps(verify(a.review,a.client,a.server,a.libdir),indent=2)+'\n')
