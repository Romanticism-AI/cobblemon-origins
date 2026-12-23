"""Separate exact OFF Kilnfall + previously signed-scope Stormcatch Mojang codec."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,subprocess
from verify_late_industrial_geology_native_codec import h,need,REGION
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
CAND='09aadb011aa5f92e9399a75eaa9b65c75854cf90f9297440cc3ad6becd940add'
V2='ead20485acc42ab74ee467123eb22c55a017fa9b34b40df823f90a2dc1f11ef6'
V3='c5eb2d54c5b88a6439b952f18555d540c541a3d32a437d883ec0e3f434f5e3da'
V4='a55ba20164135a1e794c397fe14fb7e04952eaf36d3801b6ba6b07837938b360'
V5='41f5593a4fe146e934207d73844ddb5525378b156f54a610406b430e64547e8d'
V6='fb1915b3988cb5299528cadbf901aaf0f63f650ae11e851bc526bcd981eefcd5'
V7='171ded9458a7d158fc3e749c95d86c459b7057a22a46f9ee2567a5444affe109'
def audit(archive,server_jar,java):
    scope=h(archive.read_bytes());need(scope in(CAND,V2,V3,V4,V5,V6,V7)and h(server_jar.read_bytes())==SERVER_SHA256,'wrong exact combined native basin or server')
    with TemporaryDirectory(prefix='origins-kilnfall-native-')as work:
        root=Path(work)
        with ZipFile(server_jar)as z:cp=[z.extract(n,root)for n in z.namelist()if JAR_PATH.fullmatch(n)and '..'not in Path(n).parts]
        with ZipFile(archive)as z:
            r=json.loads(z.read('geometry-receipt.json'));need(len(z.namelist())==len(set(z.namelist()))and set(z.namelist())=={'README.txt','geometry-receipt.json',*r['regions']}and r['schema']=='origins.world-zero.offline-anvil-receipt.v1','wrong native archive')
            need((r['terrain_chunks'],r['dry_blocks'],r['source_water'])==(53658,160797359 if scope==CAND else 160797583 if scope==V2 else 160797612 if scope==V3 else 160798627 if scope==V4 else 160798858 if scope==V5 else 160799963 if scope==V6 else 160802661,2283),'wrong exact combined native census')
            s=r['composition']['kilnfallAshBasin'];need((s['actualNativeNewChunks'],s['actualNativeAddedBlocks'],s['actualNewTerrainColumns'])==(323,2017233,100843),'wrong exact new Moltres scope')
            for n,v in r['regions'].items():
                need(REGION.fullmatch(n)and z.getinfo(n).file_size<270000000,'wrong region path/size');raw=z.read(n);need(h(raw)==v['sha256'],'native region integrity mismatch')
                p=root/n;p.parent.mkdir(exist_ok=True);p.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        source=Path(__file__).with_name('VanillaLampRoofAudit.java').resolve()
        run=subprocess.run([java,'-Xmx768m','-cp',os.pathsep.join(cp),str(source),str(root),'full','reedlock-sedge'],cwd=root,check=True,capture_output=True,text=True,timeout=360)
        return {'schema':'origins/kilnfall-full-native-codec/1','archive':scope,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'actualNewNativePackets':323,'actualAllNativePackets':53658,'actualWaterAuthorityUnchanged':2283,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='/usr/bin/java');print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
