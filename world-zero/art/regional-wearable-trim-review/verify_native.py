"""Released Java registry/trim/atlas path and codec witness, no launched client or server."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
def verify(review,client,server,libdir,java='java'):
 require(sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact stock inputs')
 libs=libraries(server,libdir);source=HERE/'VanillaWearableTrimAudit.java'
 javap={}
 with TemporaryDirectory(prefix='origins-native-wear-trim-') as t:
  root=Path(t);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
  for cls in ('gol','cwx','gqq','cxk','cxa'):
   mode='-v' if cls=='cwx' else '-c'
   q=subprocess.run([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p',mode,'-classpath',str(client.resolve()),cls],cwd=root,check=True,capture_output=True,text=True,timeout=60)
   javap[cls]=q.stdout
  require('Method cxk.a:(Lcuq;I)I' in javap['gol'] and 'Field kq.K:Lkp;' in javap['gol'] and 'Method cwx.a:(Ljm;)Lakr;' in javap['gol'] and 'Method cwx.b:(Ljm;)Lakr;' in javap['gol'],'actual worn renderer path')
  require('trims/models/armor/\\u0001_\\u0001' in javap['cwx'] and 'trims/models/armor/\\u0001_leggings_\\u0001' in javap['cwx'],'native trim sprite paths')
  require('Field gqs.h:Lcom/mojang/serialization/Codec;' in javap['gqq'] and 'InterfaceMethod java/util/List.addAll' in javap['gqq'],'native additive atlas loader')
  require('String rgb' in javap['cxk'] and 'String show_in_tooltip' in javap['cxk'],'native dye fields')
  require('String asset_id' in javap['cxa'] and 'String template_item' in javap['cxa'] and 'String decal' in javap['cxa'],'native trim registry codec')
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',cp,'-d',str(root),str(source)],cwd=root,check=True,timeout=80)
  q=subprocess.run([java,'-Xmx1000m','-XX:+UseSerialGC','-cp',os.pathsep.join((str(root),cp)),'origins.qa.VanillaWearableTrimAudit',str(review.resolve()),str(client.resolve())],cwd=root,check=True,capture_output=True,text=True,timeout=140)
  receipt=q.stdout.strip();require('9 pattern records, 36 dyed_color records, 18 exact custom namespace sprite paths, 10 negative controls, additive atlas source codec' in receipt,'native receipt')
 return {'schema':'origins/regional-wearable-trim-native-codec/1','clientSHA1':CLIENT,'serverSHA256':SERVER,'reviewZipSHA256':digest(review),'sourceSHA256':digest(source),'verifiedLibraries':len(libs),'stockBytecodeDisassemblySHA256':{k:sha256(v.encode()).hexdigest() for k,v in javap.items()},'nativePatternCodecParsed':9,'nativeDyedColorCodecRoundTrips':36,'nativeTrimSpritePaths':18,'nativeAtlasSourceCodecsParsed':2,'negativeControls':10,'nativeRegistryBootstrapOnly':True,'nativeClientStarted':False,'nativeServerStarted':False,'GPUOpened':False,'registryWorldMounted':False,'nativeClientVisualVerified':False,'officialReceipt':receipt}
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('review','client','server','libdir','out'):p.add_argument(k,type=Path)
 a=p.parse_args();a.out.write_text(json.dumps(verify(a.review,a.client,a.server,a.libdir),indent=2)+'\n')
