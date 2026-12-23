"""Exact Mojang 1.21.1 native region codec check, no server or gameplay."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,re,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
FULL='e2c7b1f2c7a56ba54519541747c7ceca792c2deccade43251b57167df6c59f3f'
RAVINE='64b18905cccac9a17e479372e8fde7e43f7ac05a6aaa6e30d336af4fe02fb20e'
TERRACE='1b8020bc88f8ba2a5a82f25c1caea15b1664a233809c815b016f09dc220223b3'
DEPTH='59071a7ab035fc3bc0faaf327e692ed080007e3f0da135375c695fa050e76525'
CANDIDATES={FULL:155641700,RAVINE:155647800,TERRACE:155649046,DEPTH:155649283}
REGION=re.compile(r'region/r[.](-?\d+)[.](-?\d+)[.]mca\Z')
def h(raw):return sha256(raw).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def audit(archive,server_jar,java):
    selected=h(archive.read_bytes())
    need(selected in CANDIDATES,'exact protected geology, ravine, terrace or industrial depth candidate only')
    need(h(server_jar.read_bytes())==SERVER_SHA256,'wrong Mojang 1.21.1 bundle')
    if os.sep in java:java=str(Path(java).resolve(strict=True))
    with TemporaryDirectory(prefix='origins-broad-corridor-native-') as work:
        root=Path(work)
        with ZipFile(server_jar) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
        with ZipFile(archive) as z:
            names=z.namelist();r=json.loads(z.read('geometry-receipt.json'))
            need(r['schema']=='origins.world-zero.offline-anvil-receipt.v1' and len(names)==len(set(names)) and set(names)=={'README.txt','geometry-receipt.json',*r['regions']},'wrong archive inventory')
            need(r["source_water"]==2127 and r['terrain_chunks']==52820 and r['dry_blocks']==CANDIDATES[selected],'wrong exact native census')
            for n,v in r['regions'].items():
                need(REGION.fullmatch(n) and z.getinfo(n).file_size<270_000_000,'invalid region path')
                raw=z.read(n);need(h(raw)==v['sha256'],'region integrity mismatch')
                path=root/n;path.parent.mkdir(exist_ok=True);path.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        source=Path(__file__).with_name('VanillaLampRoofAudit.java').resolve()
        argv=[java,'-Xmx768m','-cp',os.pathsep.join(cp),str(source),str(root)]
        argv.append('full')
        run=subprocess.run(argv,cwd=root,check=True,timeout=300,capture_output=True,text=True)
        return {'archive':selected,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'fixtureOnly':False,
                'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='java')
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True))
