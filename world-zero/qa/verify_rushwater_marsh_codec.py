"""Exact Mojang 1.21.1 native region codec check, no server or gameplay."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,re,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
FIXTURE='299b5272ac6c007ec4ed4e6e4dcaaca707964d5116dc1faf896d10d3f732b145'
FULL='634e863b772e1933a68f5a5699ff2c46e35365c79398818dcf4c0e770924f601'
REGION=re.compile(r'region/r[.](-?\d+)[.](-?\d+)[.]mca\Z')
def h(raw):return sha256(raw).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def audit(archive,server_jar,java):
    selected=h(archive.read_bytes())
    need(selected in (FIXTURE,FULL),'exact Rushwater marsh candidate only')
    need(h(server_jar.read_bytes())==SERVER_SHA256,'wrong Mojang 1.21.1 bundle')
    if os.sep in java:java=str(Path(java).resolve(strict=True))
    with TemporaryDirectory(prefix='origins-rushwater-marsh-native-') as work:
        root=Path(work)
        with ZipFile(server_jar) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
        with ZipFile(archive) as z:
            names=z.namelist();r=json.loads(z.read('geometry-receipt.json'))
            need(r['schema']=='origins.world-zero.offline-anvil-receipt.v1' and len(names)==len(set(names)) and set(names)=={'README.txt','geometry-receipt.json',*r['regions']},'wrong archive inventory')
            need(r['source_water']==(115 if selected==FIXTURE else 228) and r['terrain_chunks']==(4 if selected==FIXTURE else 16909),'wrong exact native census')
            for n,v in r['regions'].items():
                need(REGION.fullmatch(n) and z.getinfo(n).file_size<270_000_000,'invalid region path')
                raw=z.read(n);need(h(raw)==v['sha256'],'region integrity mismatch')
                path=root/n;path.parent.mkdir(exist_ok=True);path.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        source=Path(__file__).with_name('VanillaRushwaterMarshAudit.java').resolve()
        argv=[java,'-Xmx768m','-cp',os.pathsep.join(cp),str(source),str(root)]
        if selected==FULL:argv.append('full')
        run=subprocess.run(argv,cwd=root,check=True,timeout=180,capture_output=True,text=True)
        return {'archive':selected,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'fixtureOnly':selected==FIXTURE,
                'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='java')
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True))
