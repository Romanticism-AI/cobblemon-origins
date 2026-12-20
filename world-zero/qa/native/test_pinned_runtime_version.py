"""Actual Fabric Loader friendly version against exact official Cobblemon metadata."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,re,subprocess
WORLD=Path(__file__).resolve().parents[2]
COBBLE='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
LOADER='d0c5a082e07410aaff9de7ab196aa6b4236002870f9ba3ad5c1260fcce5110ad'
HOSTS=('wildlife/bond/native_damage/PrivateHunterDamageHost.java',
       'wildlife/bond/native_damage/PrivateHunterSessionObserver.java',
       'fishing/native/settlement/MeltwaterClosedHost.java',
       'qa/native/private_lifecycle/FabricPrivateLifecycle.java')
SOURCE='''import net.fabricmc.loader.api.Version;
public final class VersionExact {
 public static void main(String[] args)throws Exception {
  String actual=Version.parse(args[0]).getFriendlyString();
  if(!actual.equals("1.8.4+1.21.1")||actual.equals("1.8.4"))throw new AssertionError("wrong native metadata");
  if(Version.parse("1.8.4").getFriendlyString().equals(actual))throw new AssertionError("plain release wrongly matches");
  System.out.println(actual);
 }
}
'''
def sha(p):return sha256(p.read_bytes()).hexdigest()
def main(a):
    assert sha(a.loader)==LOADER and sha(a.cobblemon)==COBBLE
    with ZipFile(a.cobblemon) as z:
        version=json.loads(z.read('fabric.mod.json'))['version']
    assert version=='1.8.4+1.21.1'
    with TemporaryDirectory() as tmp:
        p=Path(tmp)/'VersionExact.java';p.write_text(SOURCE)
        seen=subprocess.check_output([a.java,'--class-path',str(a.loader.resolve()),str(p),version],text=True).strip()
    assert seen==version
    matched=[]
    for host in HOSTS:
        literals=re.findall(r'loaded\("cobblemon",\s*"([^"]+)"\)',(WORLD/host).read_text())
        assert literals==[seen],(host,literals,seen)
        matched.append(host)
    print(json.dumps({'metadata':version,'nativeFriendlyVersion':seen,'oldPlainLiteralRejected':True,
        'exactHosts':matched,'nativeRuntimeLaunched':False,'artifactModified':False},indent=2))
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('loader',type=Path);p.add_argument('cobblemon',type=Path)
    p.add_argument('--java',default='java');main(p.parse_args())
