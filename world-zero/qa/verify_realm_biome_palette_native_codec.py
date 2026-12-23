"""Run exact official Mojang ChunkSerializer biome codec on the three OFF packets."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
OLD='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
NEW='b6367b9f13d78794a75a51db434ed217fc5e047668ee7b603481a49c42dc2f70'
MIXED='e9dc1b833014f04afd0136e1894a466bbaaba78cd716ac1f5bff2835e93d50ed'
def h(p):return sha256(p.read_bytes()).hexdigest()
def audit(before,after,server_jar,java):
    scope=h(after)
    if h(before)!=OLD or scope not in (NEW,MIXED) or h(server_jar)!=SERVER_SHA256:raise ValueError('wrong pinned archives or official server bundle')
    with TemporaryDirectory(prefix='origins-biome-native-codec-')as w:
        root=Path(w)
        with ZipFile(server_jar)as z:classpath=[z.extract(n,root)for n in z.namelist()if JAR_PATH.fullmatch(n)and '..'not in Path(n).parts]
        names=('r.-3.-1.mca','r.2.0.mca','r.-2.1.mca')
        roots=[root/'before',root/'after']
        for p,d in zip((before,after),roots):
            d.mkdir()
            with ZipFile(p)as z:
                for n in names:(d/n).write_bytes(z.read('region/'+n))
        source=Path(__file__).with_name('VanillaRealmBiomePaletteAudit.java').resolve()
        run=subprocess.run([java,'-Xmx768m','-cp',os.pathsep.join(classpath),str(source),*map(str,roots),*(['mixed-quart'] if scope==MIXED else [])],cwd=root,check=True,timeout=180,text=True,capture_output=True)
        if 'PASS official native ChunkSerializer biome codec:' not in run.stdout:raise RuntimeError(run.stdout+run.stderr)
        return {'before':OLD,'archive':scope,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'runtimeActivated':False,'nativePlayed':False,'weatherApproved':False,'spawnApproved':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','server_jar'):p.add_argument(k,type=Path)
    p.add_argument('--java',default='/usr/bin/java')
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
