"""Run dedicated real Fabric/Cobblemon GameTest on exact reviewed old/new Anvil
packets in a disposable test jar. Production world is NEVER mounted. Supply
the exact Woodland base and the separately authored OFF candidate/resources.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from hashlib import sha256
from io import BytesIO
import json,os,re,shutil,subprocess,sys
W=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(W/p) for p in ('','economy','platform','continental','qa','fishing/native/settlement')]
from compile_rebuilt_reference import PINS,REMAPPER,KOTLIN
from stage_rebuilt_reference import fetch
from galespine_lee_spall import records,payload,chunk_key
from author_woodland_capture_nursery_anvil import BASE,PAL,region_name,route_readback
GAME_TEST='e1f490b31ee11026be2d3922b28edd0e2bc83af49b458c90619edeaf1b4532fb'
URL='https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-gametest-api-v1/2.0.6%2B6fc22b9919/fabric-gametest-api-v1-2.0.6%2B6fc22b9919.jar'
TEST='originsnurseryanvilgametest.actualcandidatenativerawpaletteandheights'
def h(x):return sha256(x).hexdigest()
def need(ok,m):
 if not ok:raise ValueError(m)
def exact_resources(base,archive,resources):
 mraw=(resources/'manifest.json').read_bytes();m=json.loads(mraw)
 need(m['base']==BASE==h(base.read_bytes()) and m['review']==PAL and m['candidateArchive']==h(archive.read_bytes()) and m['modifiedStates']==61 and m['activation'] is False and m['guardInstalled'] is False,'wrong exact separate candidate sources')
 names={'manifest.json'};chunk_count=0
 with ZipFile(base) as old,ZipFile(archive) as new:
  for q in m['chunks']:
   cx,cz=q['cx'],q['cz'];n=region_name(cx,cz);k=chunk_key(cx,cz)
   for side,arc,pin in (('old',old,'baseChunkSha256'),('new',new,'candidateChunkSha256')):
    filename=q[side];need(re.fullmatch(r'c_-?\d+_-?\d+_(old|new)\.nbt',filename) and filename not in names,'foreign or repeated raw packet file')
    raw=(resources/filename).read_bytes();need(h(raw)==q[pin] and raw==payload(records(arc.read(n))[k]),'raw GameTest packet is not exact archive packet');names.add(filename)
   chunk_count+=1
 need({x.name for x in resources.iterdir()}==names and chunk_count==len(m['chunks']) and sum(x['newModStates'] for x in m['chunks'])==61,'wrong exact resource roster')
 return m,mraw,route_readback(base.read_bytes(),archive)
def run(inputs,base,archive,resources,out,java,gametest=None):
 inputs=inputs.resolve(strict=True);base=base.resolve(strict=True);archive=archive.resolve(strict=True);resources=resources.resolve(strict=True);out=out.resolve()
 need(not out.exists() and 'mods' not in out.parts,'new isolated test output required')
 m,mraw,routes=exact_resources(base,archive,resources)
 out.mkdir(mode=0o700);paths={k:inputs/(k+'.jar') for k in PINS}
 for key,path in paths.items():need(h(path.read_bytes())==PINS[key],'wrong official input '+key)
 if gametest is None:gametest=out/'gametest.jar';fetch(URL,GAME_TEST,gametest)
 else:gametest=gametest.resolve(strict=True);need(h(gametest.read_bytes())==GAME_TEST,'wrong official game test jar')
 libs=out/'libs';libs.mkdir();loader_libs=inputs/'loader-libs'
 with ZipFile(paths['loader']) as z:deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
 selected=[]
 for d in deps:
  _,name,version=d['name'].split(':');name=name+'-'+version+'.jar';raw=(loader_libs/name).read_bytes();need(h(raw)==d['sha256'],'wrong loader dependency');p=libs/name;p.write_bytes(raw);selected.append(p)
 with ZipFile(paths['mojang']) as z:
  (out/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
  for name in z.namelist():
   if name.startswith('META-INF/libraries/') and name.endswith('.jar'):
    dest=libs/Path(name).name;need(not dest.exists(),'duplicate dependency');dest.write_bytes(z.read(name))
 with ZipFile(paths['cobblemon']) as z,ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as k:
  raw=k.read('META-INF/jars/kotlin-stdlib-2.2.20.jar');need(h(raw)==KOTLIN,'wrong Kotlin dependency');(out/'kotlin.jar').write_bytes(raw)
 (out/'RemapOnly.java').write_text(REMAPPER)
 cp=os.pathsep.join(map(str,sorted(libs.glob('*.jar'))))
 subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',os.pathsep.join((str(paths['loader']),str(paths['intermediary']),cp)),'RemapOnly.java'],cwd=out,check=True,timeout=120)
 remap=out/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar';classes=out/'classes';classes.mkdir()
 source=Path(__file__).resolve().with_name('OriginsNurseryAnvilGameTest.java')
 cp=os.pathsep.join(map(str,(remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
 subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),str(source)],cwd=out,check=True,timeout=60)
 mods=out/'mods';mods.mkdir()
 for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
 meta={'schemaVersion':1,'id':'origins_nursery_anvil_test_only','version':'1.0.0','name':'ORIGINS native exact OFF nursery Anvil codec','environment':'server','entrypoints':{'fabric-gametest':['origins.gametest.OriginsNurseryAnvilGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
 with ZipFile(mods/'origins-native-nursery-anvil-test-only.jar','x') as z:
  z.writestr('fabric.mod.json',json.dumps(meta))
  for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
  for p in sorted(resources.iterdir()):z.write(p,'origins-nursery-review/'+p.name)
 (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25578\n')
 cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)));report=out/'gametest.xml';log=out/'native-gametest.log'
 with log.open('xb') as stream:
  result=subprocess.run([java,'-Xmx1600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
 need(report.is_file(),'actual native GameTest report absent');cases=ET.parse(report).getroot().findall('.//testcase')
 need(result.returncode==0 and len(cases)==1 and cases[0].get('name')==TEST and all(cases[0].find(x) is None for x in ('failure','error','skipped')),'actual native candidate GameTest failed; inspect XML/log')
 logtext=log.read_text(errors='replace');line=next((s for s in logtext.splitlines() if 'ORIGINS_NURSERY_ANVIL_NATIVE PASS ' in s),None)
 expect=f"chunks={len(m['chunks'])} priorOccupied={sum(x['oldOccupiedExact'] for x in m['chunks'])} modStates=61 changedHeightColumns={sum(len(x['changedHeightColumns']) for x in m['chunks'])} candidate={m['candidateArchive']}"
 need(line is not None and line.endswith(expect),'actual native candidate validation counts changed')
 receipt=dict(schema='origins/dec23-native-nursery-anvil-gametest-review/1',actualGameTestServerExecuted=True,base=BASE,candidateArchive=m['candidateArchive'],manifestSha256=h(mraw),test=TEST,exactNativeRawPaletteAndHeightPredicatesObserved=True,actualNativeChunks=len(m['chunks']),actualPreservedOccupiedStates=sum(x['oldOccupiedExact'] for x in m['chunks']),actualModStates=61,actualChangedHeightColumns=sum(len(x['changedHeightColumns']) for x in m['chunks']),**routes,reportSha256=h(report.read_bytes()),logSha256=h(log.read_bytes()),sourceSha256=h(source.read_bytes()),officialSourcePins=PINS,gametestJarSha256=GAME_TEST,productionRuntimeMounted=False,guardInstalled=False,resourceCreditsAuthorized=False,nativeAuthenticationObserved=False,alphaReady=False)
 (out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');return receipt
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for name in ('inputs','base','archive','resources','out'):p.add_argument(name,type=Path)
 p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path);a=p.parse_args();print(json.dumps(run(**vars(a)),sort_keys=True,indent=2))
