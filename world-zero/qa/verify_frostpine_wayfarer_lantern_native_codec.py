"""Wayfarer V11 exact native hanging soul-lantern codec."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os,subprocess
from verify_late_industrial_geology_native_codec import h,need,REGION
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
V11='944bd76c4f520956e5246fb8c21e53da8689826f1ac806e0a5de1f296b1cf3a0'
def audit(archive,server_jar,java):
    scope=h(archive.read_bytes());need(scope==V11 and h(server_jar.read_bytes())==SERVER_SHA256,'wrong exact combined native archive/server')
    with TemporaryDirectory(prefix='origins-frostpine-kettle-native-')as td:
        root=Path(td)
        with ZipFile(server_jar)as z:cp=[z.extract(n,root)for n in z.namelist()if JAR_PATH.fullmatch(n)and '..'not in Path(n).parts]
        with ZipFile(archive)as z:
            r=json.loads(z.read('geometry-receipt.json'));need(len(z.namelist())==len(set(z.namelist()))and set(z.namelist())=={'README.txt','geometry-receipt.json',*r['regions']}and r['schema']=='origins.world-zero.offline-anvil-receipt.v1','wrong exact native archive inventory')
            need((r['terrain_chunks'],r['dry_blocks'],r['source_water'])==(53687,161095437,2283),'wrong exact three-region terrain census')
            s=r['composition']['frostpineKettleCirque'];need((s['actualNativeNewChunks'],s['actualNativeAddedBlocks'],s['actualNativeNewTerrainColumns'])==(29,256870,11713),'wrong exact Articuno native addition')
            for n,v in r['regions'].items():
                need(REGION.fullmatch(n)and z.getinfo(n).file_size<270000000,'wrong native region path/size');raw=z.read(n);need(h(raw)==v['sha256'],'native region integrity mismatch')
                p=root/n;p.parent.mkdir(exist_ok=True);p.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        original=Path(__file__).with_name('VanillaLampRoofAudit.java').resolve()
        need(h(original.read_bytes())=='83528a954f16c69a43434900dd3b44849f4b18736a203bddb00d6ac3d637dad4','old exact native verifier changed')
        old=original.read_text();needle='if(m.size()!=127)throw new IllegalStateException("lamp shape census");return m;'
        need(old.count(needle)==1,'old exact Java shape return changed')
        # Independent Java enumeration derived from deliberate authored dimensions;
        # no trust in receipt-provided shape list or loosened world parser.
        new='''if(m.size()!=127)throw new IllegalStateException("lamp shape census");
 for(int u=-5;u<=5;u++)for(int v=-4;v<=4;v++){
  String material=Math.abs(u)==5||Math.abs(v)==4?"dark_oak":"spruce";
  String where=(-1693+u)+","+(91-Math.abs(v))+","+(-660+v);
  String oldShape=m.put(where,v==0?slab(material,"bottom"):stair(material,v<0?"south":"north","bottom"));
  if(oldShape!=null)throw new IllegalStateException("overlapping separate roof scope");
 }
 if(m.size()!=226)throw new IllegalStateException("independent Wayfarer shape census");
 for(int u=-3;u<=0;u++)m.put((-1693+u)+",84,-662",slab("dark_oak","bottom"));
 for(int u=0;u<=3;u++)m.put((-1693+u)+",84,-658",slab("dark_oak","bottom"));
 m.put("-1696,85,-660",slab("spruce","top"));if(m.size()!=235)throw new IllegalStateException("independent Wayfarer furniture census");
 for(int u=-5;u<=-4;u++)for(int v=-3;v<=-1;v++)if(m.remove((-1693+u)+","+(91-Math.abs(v))+","+(-660+v))==null)throw new IllegalStateException("old chimney roof shape missing");
 if(m.remove("-1696,84,-662")==null)throw new IllegalStateException("old hearth bench end missing");
 for(int u=6;u<=7;u++)for(int v=-2;v<=2;v++)m.put((-1693+u)+",88,"+(-660+v),slab("dark_oak","bottom"));
 for(int y:new int[]{85,87})m.put("-1696,"+y+",-658",slab("spruce","top"));
 if(m.size()!=240)throw new IllegalStateException("independent portico and shelf census");
 if(m.remove("-1687,88,-661")==null)throw new IllegalStateException("previous porch slab missing");
 m.put("-1687,87,-661","Block{minecraft:soul_lantern}[hanging=true,waterlogged=false]");
 m.put("-1693,86,-660","Block{minecraft:soul_lantern}[hanging=true,waterlogged=false]");
 if(m.size()!=241)throw new IllegalStateException("independent two native hanging lantern shapes");return m;'''
        shapeGuard='desc.contains("_stairs}")||desc.contains("_slab}")'
        need(old.count(shapeGuard)==1,'changed native exact partial state scanner')
        source=root/'VanillaWayfarerRoofAudit.java';source.write_text(old.replace(needle,new).replace(shapeGuard,shapeGuard+'||desc.startsWith("Block{minecraft:soul_lantern}")').replace('public class VanillaLampRoofAudit','public class VanillaWayfarerRoofAudit'))
        run=subprocess.run([java,'-XX:-UsePerfData','-Xmx768m','-cp',os.pathsep.join(cp),str(source),str(root),'full','reedlock-sedge'],cwd=root,check=True,capture_output=True,text=True,timeout=360)
        return {'schema':'origins/frostpine-wayfarers-rest-soul-lantern-native-codec/1','archive':scope,'officialJar':SERVER_SHA256,'nativeReadback':run.stdout.strip(),'actualNewNativePackets':29,'actualAllNativePackets':53687,'actualWaterAuthorityUnchanged':2283,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='/usr/bin/java');print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
