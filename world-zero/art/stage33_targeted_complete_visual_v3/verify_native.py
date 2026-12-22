"""Official model/selector and ImageIO review for exact V3 candidate; no activation."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
from hashlib import sha1
import os,sys,json,subprocess
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'gathering_node_shell_models'))
from verify_stock_model_codec import CLIENT,SERVER,libraries,require,digest
VARIANT='d273681ac2a036f2e3fc4fb704112437f51fb0870c93af5b74f08639f6b07eb1'
def verify(pack,client,server,libdir,java):
    require(digest(pack)==VARIANT and sha1(client.read_bytes()).hexdigest()==CLIENT and digest(server)==SERVER,'exact targeted native scope')
    libs=libraries(server,libdir)
    sources=[H.parent/'stage33_signature_native_carrier_review/NativeSignatureCarrierAudit.java',H.parent/'stage33_complete_inventory_review/CompleteInventoryAudit.java']
    with TemporaryDirectory(prefix='origins-v3-native-art-') as t:
        root=Path(t);cp=os.pathsep.join([str(client.resolve()),*(str(q) for q in libs)])
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-cp',cp,'-d',str(root),*(str(s) for s in sources)],cwd=root,check=True,timeout=80)
        q=subprocess.run([java,'-Xmx512m','-XX:+UseSerialGC','-cp',os.pathsep.join([str(root),cp]),'origins.qa.CompleteInventoryAudit',str(pack.resolve()),str(client.resolve()),'targeted-v3'],cwd=root,check=True,capture_output=True,text=True,timeout=120).stdout.strip()
        require('10,668 native cross-carrier threshold/fallback checks' in q and '147x16 and 6x32' in q,'targeted native codec result')
    return {'schema':'origins/targeted-v3-native-stock-codec/1','archive':VARIANT,'nativeSelectedRoutes':376,'nativeDrop16':147,'nativeDrop32':6,'nativeGlobalThresholdCases':10668,'nativeClientStarted':False,'nativeServerStarted':False,'visualApproval':False,'nativeIssuance':False,'receipt':q}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('pack','client','server','libdir'):p.add_argument(k,type=Path)
    p.add_argument('--java',default='java')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
