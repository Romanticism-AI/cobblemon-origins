"""Exact Wayfarer’s Rest V7 native Mojang codec, OFF."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,subprocess
from verify_late_industrial_geology_native_codec import h,need,REGION
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
V7='3a6233531c29778a57119169b3b6aaa2b14f95638524ac0ebdb48da7e8e31859'
def audit(archive,server_jar,java):
    scope=h(archive.read_bytes());need(scope==V7 and h(server_jar.read_bytes())==SERVER_SHA256,'wrong exact combined native archive/server')
    with TemporaryDirectory(prefix='origins-frostpine-kettle-native-')as td:
        root=Path(td)
        with ZipFile(server_jar)as z:cp=[z.extract(n,root)for n in z.namelist()if JAR_PATH.fullmatch(n)and '..'not in Path(n).parts]
        with ZipFile(archive)as z:
            r=json.loads(z.read('geometry-receipt.json'));need(len(z.namelist())==len(set(z.namelist()))and set(z.namelist())=={'README.txt','geometry-receipt.json',*r['regions']}and r['schema']=='origins.world-zero.offline-anvil-receipt.v1','wrong exact native archive inventory')
            need((r['terrain_chunks'],r['dry_blocks'],r['source_water'])==(53687,161095351,2283),'wrong exact three-region terrain census')
            s=r['composition']['frostpineKettleCirque'];need((s['actualNativeNewChunks'],s['actualNativeAddedBlocks'],s['actualNativeNewTerrainColumns'])==(29,256870,11713),'wrong exact Articuno native addition')
            for n,v in r['regions'].items():
                need(REGION.fullmatch(n)and z.getinfo(n).file_size<270000000,'wrong native region path/size');raw=z.read(n);need(h(raw)==v['sha256'],'native region integrity mismatch')
                p=root/n;p.parent.mkdir(exist_ok=True);p.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        source=Path(__file__).with_name('VanillaLampRoofAudit.java').resolve()
        run=subprocess.run([java,'-XX:-UsePerfData','-Xmx768m','-cp',os.pathsep.join(cp),str(source),str(root),'full','reedlock-sedge'],cwd=root,check=True,capture_output=True,text=True,timeout=360)
        return {'schema':'origins/frostpine-wayfarers-rest-full-native-codec/1','archive':scope,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'actualNewNativePackets':29,'actualAllNativePackets':53687,'actualWaterAuthorityUnchanged':2283,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='/usr/bin/java');print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
