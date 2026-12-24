"""Exact combined Frostpine Kettle descendant official native Mojang codec."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,subprocess
from verify_late_industrial_geology_native_codec import h,need,REGION
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
CAND='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
V2='f00337ede9d3fc3a88fc22a3a556fbfec15f86f414b5267a7493f237fe2c5dd1'
V3='5832be2ec53f3526b9c772e4a966ad491626137d0f4ff7d3f8d6980e8317d917'
V4='b0ced0244dd19a85f66596243e2ded90bb7ccc403643b0e14695ed257830bf90'
V5='883395167d3746e479e57cdcf62d7f0c9b5aba1f83b7987591615e3e6f19b3b3'
V6='423d7b084f73f071ce6298def284929e5c2fa026f7146e7314f85eb2a17dc3eb'
def audit(archive,server_jar,java):
    scope=h(archive.read_bytes());need(scope in(CAND,V2,V3,V4,V5,V6)and h(server_jar.read_bytes())==SERVER_SHA256,'wrong exact combined native archive/server')
    with TemporaryDirectory(prefix='origins-frostpine-kettle-native-')as td:
        root=Path(td)
        with ZipFile(server_jar)as z:cp=[z.extract(n,root)for n in z.namelist()if JAR_PATH.fullmatch(n)and '..'not in Path(n).parts]
        with ZipFile(archive)as z:
            r=json.loads(z.read('geometry-receipt.json'));need(len(z.namelist())==len(set(z.namelist()))and set(z.namelist())=={'README.txt','geometry-receipt.json',*r['regions']}and r['schema']=='origins.world-zero.offline-anvil-receipt.v1','wrong exact native archive inventory')
            need((r['terrain_chunks'],r['dry_blocks'],r['source_water'])==(53687,161059531 if scope==CAND else 161069052 if scope==V2 else 161072212 if scope==V3 else 161072412 if scope==V4 else 161072810 if scope==V5 else 161095128,2283),'wrong exact three-region terrain census')
            s=r['composition']['frostpineKettleCirque'];need((s['actualNativeNewChunks'],s['actualNativeAddedBlocks'],s['actualNativeNewTerrainColumns'])==(29,256870,11713),'wrong exact Articuno native addition')
            for n,v in r['regions'].items():
                need(REGION.fullmatch(n)and z.getinfo(n).file_size<270000000,'wrong native region path/size');raw=z.read(n);need(h(raw)==v['sha256'],'native region integrity mismatch')
                p=root/n;p.parent.mkdir(exist_ok=True);p.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        source=Path(__file__).with_name('VanillaLampRoofAudit.java').resolve()
        run=subprocess.run([java,'-XX:-UsePerfData','-Xmx768m','-cp',os.pathsep.join(cp),str(source),str(root),'full','reedlock-sedge'],cwd=root,check=True,capture_output=True,text=True,timeout=360)
        return {'schema':'origins/frostpine-kettle-full-native-codec/1','archive':scope,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'actualNewNativePackets':29,'actualAllNativePackets':53687,'actualWaterAuthorityUnchanged':2283,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='/usr/bin/java');print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
