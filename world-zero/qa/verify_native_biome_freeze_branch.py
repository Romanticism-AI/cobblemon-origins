"""Official bytecode climate branch witness, no level boot."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
def h(p):return sha256(p.read_bytes()).hexdigest()
def audit(server_jar,loader,loader_libs,java):
    if h(server_jar)!=SERVER_SHA256:raise ValueError('wrong exact official Mojang bundle')
    with TemporaryDirectory(prefix='origins-weather-branch-')as d:
        root=Path(d)
        with ZipFile(server_jar)as z:cp=[Path(z.extract(n,root))for n in z.namelist()if JAR_PATH.fullmatch(n)and '..'not in Path(n).parts]
        with ZipFile(loader)as z:r=json.loads(z.read('fabric-installer.json'))
        for e in r['libraries']['common']:
            _,name,version=e['name'].split(':')
            if name not in ('asm','asm-tree'):continue
            p=loader_libs/(name+'-'+version+'.jar')
            if h(p)!=e['sha256']:raise ValueError('wrong exact ASM from pinned loader installer')
            cp.append(p.resolve())
        source=Path(__file__).with_name('NativeBiomeFreezeBranchAudit.java').resolve()
        inner=root/'META-INF/versions/1.21.1/server-1.21.1.jar'
        run=subprocess.run([java,'-cp',os.pathsep.join(map(str,cp)),str(source),str(inner)],cwd=root,check=True,capture_output=True,text=True,timeout=60)
        return {'schema':'origins/native-climate-freeze-branch-audit/1','officialServerJar':SERVER_SHA256,'actualOfficialInnerSha':h(inner),'actualNativeAudit':run.stdout.strip(),'weatherClearAloneProtectsColdSourceWater':False,'randomTickSpeedZeroSuppressesNativeIceandsnowLoop':True,'runtimeActivated':False,'gameTestRequiredForActualWorldMutation':True}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('server_jar',type=Path);p.add_argument('loader',type=Path);p.add_argument('loader_libs',type=Path);p.add_argument('--java',default='/usr/bin/java')
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
