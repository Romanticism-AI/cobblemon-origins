"""Separate exact OFF Stormcatch full Mojang native world codec audit."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,subprocess
from verify_late_industrial_geology_native_codec import h,need,REGION
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
FULL='e1d04ca50b9304aba5e82cff28a41e01e821a30969e49f7f3ddb3bb31bfe3501'
V2='774e98c31532b3ce0c2aaf3e5126b3a758844183069ba0e78e38d2383d514c1e'
V3='75f6a1069066f1ade63de2c9ecd35e618306e99e26bd2466728b580d355a828c'
V4='8730bb8765c1ad7eb9960a88254cac2945db1331154367e4098af393f698b5fa'
V5='9eb0f87a281a54a290f62f867d1950fe95351023044865061705462671ea758d'
V6='4ac05523217dd39d6334a84ae5078ed21ee83f53d8d5116727ab75548b09b63b'
def audit(archive,server_jar,java):
    scope=h(archive.read_bytes());need(scope in (FULL,V2,V3,V4,V5,V6) and h(server_jar.read_bytes())==SERVER_SHA256,'wrong exact native basin or server bundle')
    with TemporaryDirectory(prefix='origins-stormcatch-full-native-')as work:
        root=Path(work)
        with ZipFile(server_jar)as z:cp=[z.extract(n,root)for n in z.namelist()if JAR_PATH.fullmatch(n)and '..'not in Path(n).parts]
        with ZipFile(archive)as z:
            r=json.loads(z.read('geometry-receipt.json'))
            need(len(z.namelist())==len(set(z.namelist())) and set(z.namelist())=={'README.txt','geometry-receipt.json',*r['regions']} and r['schema']=='origins.world-zero.offline-anvil-receipt.v1','wrong exact archive inventory')
            need((r['terrain_chunks'],r['dry_blocks'],r['source_water'])==(53335,158767227 if scope==FULL else 158769193 if scope==V4 else 158777945 if scope==V5 else 158780126 if scope==V6 else 158767231,2283),'wrong exact native basin census')
            s=r['composition']['stormcatchBasin'];need(s['actualNativeNewChunks']==513 and s['actualNativeAddedBlocks']==3021370 and s['actualNewTerrainColumns']==150537,'wrong exact native basin additions')
            for n,v in r['regions'].items():
                need(REGION.fullmatch(n)and z.getinfo(n).file_size<270000000,'wrong region path/size');raw=z.read(n);need(h(raw)==v['sha256'],'native region integrity mismatch')
                p=root/n;p.parent.mkdir(exist_ok=True);p.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        source=Path(__file__).with_name('VanillaLampRoofAudit.java').resolve()
        run=subprocess.run([java,'-Xmx768m','-cp',os.pathsep.join(cp),str(source),str(root),'full','reedlock-sedge'],cwd=root,check=True,capture_output=True,text=True,timeout=360)
        return {'schema':'origins/stormcatch-full-native-codec/1','archive':scope,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'actualNewNativePackets':513,'actualAllNativePackets':53335,'actualWaterAuthorityUnchanged':2283,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='/usr/bin/java');print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
