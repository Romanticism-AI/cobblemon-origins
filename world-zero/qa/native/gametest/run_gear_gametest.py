"""Run an isolated official native equipment codec GameTest.
The detached OFF review class export is compile-only: only four exact current
gear classes and the GameTest class are packaged. No production entrypoint,
account, issuance, player mutation or existing save is mounted.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from hashlib import sha256
from io import BytesIO
import json, os, shutil, subprocess, sys
W=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(W/'fishing/native/settlement'))
from compile_rebuilt_reference import PINS,REMAPPER,KOTLIN
from stage_rebuilt_reference import fetch
GAME_TEST='e1f490b31ee11026be2d3922b28edd0e2bc83af49b458c90619edeaf1b4532fb'
URL='https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-gametest-api-v1/2.0.6%2B6fc22b9919/fabric-gametest-api-v1-2.0.6%2B6fc22b9919.jar'
EXPECTED={'originsgeargametest.nativeallordinarygearcarriers','originsgeargametest.nativetenslotsavedcodec'}
def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def run(inputs,out,java,compile_reference,gametest=None):
    inputs=inputs.resolve(strict=True);out=out.resolve()
    need(not out.exists() and 'mods' not in out.parts,'new isolated test output required')
    compile_reference=compile_reference.resolve(strict=True);manifest_path=compile_reference/'review-class-manifest.json';manifest_raw=manifest_path.read_bytes();ref=json.loads(manifest_raw)
    need(ref['schema']=='origins/detached-native-compiled-class-review/1' and ref['actualNativeInputs']==PINS and ref['runtimeActivated'] is False and ref['nativeClientObserved'] is False,'exact OFF compile-reference receipt required')
    # Validate compiler-only definitions from the exact current repo source.
    # Inlined stage/visual constants must not be sourced from stale builds.
    dep_names=('CorrectedGearScope','CorrectedSignatureTitle','Stage33BasicVisualStackFactory','Stage33GearOperationReceipt','Stage33BasicCraftReceipt','Stage33GearSavedProjection')
    dep_sources={f'equipment/native/{n}.java':h((W/f'equipment/native/{n}.java').read_bytes()) for n in dep_names}
    need(all(ref['sourceFiles'].get(k)==v for k,v in dep_sources.items()),'compile reference gear definitions are stale')
    # Compiler sees reference only. Verify every byte before constructing classpath.
    actual={p.relative_to(compile_reference).as_posix() for p in compile_reference.rglob('*.class')}
    need(actual==set(ref['classFiles']) and all(h((compile_reference/n).read_bytes())==v for n,v in ref['classFiles'].items()),'corrupt detached compile reference classes')
    out.mkdir(mode=0o700);paths={k:inputs/(k+'.jar') for k in PINS}
    for key,path in paths.items():need(h(path.read_bytes())==PINS[key],'wrong input '+key)
    if gametest is None:
        gametest=out/'gametest.jar';fetch(URL,GAME_TEST,gametest)
    else:
        gametest=gametest.resolve(strict=True);need(h(gametest.read_bytes())==GAME_TEST,'wrong game test jar')
    libs=out/'libs';libs.mkdir();loader_libs=inputs/'loader-libs'
    with ZipFile(paths['loader']) as z:deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
    selected=[]
    for d in deps:
        _,name,version=d['name'].split(':');name=name+'-'+version+'.jar';raw=(loader_libs/name).read_bytes();need(h(raw)==d['sha256'],'wrong loader lib '+name);p=libs/name;p.write_bytes(raw);selected.append(p)
    with ZipFile(paths['mojang']) as z:
        (out/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
        for name in z.namelist():
            if name.startswith('META-INF/libraries/') and name.endswith('.jar'):
                dest=libs/Path(name).name;need(not dest.exists(),'duplicate dependency '+dest.name);dest.write_bytes(z.read(name))
    with ZipFile(paths['cobblemon']) as z,ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as k:
        raw=k.read('META-INF/jars/kotlin-stdlib-2.2.20.jar');need(h(raw)==KOTLIN,'wrong Kotlin dependency');(out/'kotlin.jar').write_bytes(raw)
    (out/'RemapOnly.java').write_text(REMAPPER)
    cp=os.pathsep.join(map(str,sorted(libs.glob('*.jar'))))
    subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',os.pathsep.join((str(paths['loader']),str(paths['intermediary']),cp)),'RemapOnly.java'],cwd=out,check=True,timeout=120)
    remap=out/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
    classes=out/'classes';classes.mkdir()
    root=Path(__file__).resolve().parent;source=root/'OriginsGearGameTest.java'
    sources=[source,*[W/'equipment/native'/name for name in ('Stage33BasicNativeGear.java','Stage33GearSlotProjection.java','CorrectedGearTitle.java','CorrectedGearSavedProjection.java')]]
    cp=os.pathsep.join(map(str,(compile_reference,remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_native_gear_test_only','version':'1.0.0','name':'ORIGINS isolated equipment codec GameTest','environment':'server','entrypoints':{'fabric-gametest':['origins.equipment.OriginsGearGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    with ZipFile(mods/'origins-native-gear-test-only.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta))
        book=W/'equipment/stage33_basic_native_index.json';raw=book.read_bytes();need(h(raw)=='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0','wrong exact ordinary gear book');z.writestr('origins-stage33-basic-native-index.json',raw)
        prefixes=('OriginsGearGameTest','Stage33BasicNativeGear','Stage33GearSlotProjection','CorrectedGearTitle','CorrectedGearSavedProjection')
        compiled=sorted(classes.rglob('*.class'));need(all(p.relative_to(classes).parts[:2]==('origins','equipment') and p.stem.split('$')[0] in prefixes for p in compiled),'unexpected class in isolated fixture')
        for p in compiled:z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25591\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==len(EXPECTED) and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'one or more real GameTests did not pass; inspect XML/log')
    receipt={'schema':'origins/native-gear-gametest/1','actualGameTestServerExecuted':True,'nativeOrdinaryGearCarrierRosterCount':126,'actualLoadedRegistryPlainTitleRoundTrip':True,'physicalInventoryCells':41,'allPhysicalCellsOccupied':True,'compressedInMemoryNbtRoundTrip':True,'virtualSlotCount':4,'tenSlotSavedProjectionObserved':True,'historicalAliasRefused':True,'nativePlayerIssueObserved':False,'titleAuthorityObserved':False,'nativeAuthenticationObserved':False,'productionRuntimeMounted':False,'alphaReady':False,'tests':sorted(names),'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gameTestJarSha256':GAME_TEST,'compileReferenceManifestSha256':h(manifest_raw),'compileReferenceMounted':False,'compileOnlyDependencySourceFiles':dep_sources,'fixtureClassFiles':{p.relative_to(classes).as_posix():h(p.read_bytes()) for p in compiled},'runnerSourceSha256':h(Path(__file__).read_bytes()),'sourceFiles':{p.relative_to(W).as_posix():h(p.read_bytes()) for p in sources},'fixtureJarSha256':h((mods/'origins-native-gear-test-only.jar').read_bytes()),'gearIndexSha256':'9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0','officialSourcePins':PINS}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--compile-reference',type=Path,required=True);p.add_argument('--gametest',type=Path);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
