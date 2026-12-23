"""Run isolated actual native starter profession stock GameTests.
No production ORIGINS runtime, online accounts, or existing save is mounted.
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
EXPECTED={'originsstarterprofessiongametest.articunostarterstock','originsstarterprofessiongametest.zapdosstarterstock','originsstarterprofessiongametest.moltresstarterstock'}
# Explicit exact transitive source closure established against only released
# intermediary Minecraft/Fabric/Cobblemon and no compiled ORIGINS artifacts.
WORKSHOP=('CorrectedStarterHarvestReceipt','CorrectedStarterToolReceipt','FieldUseAdmission','FieldUseNativeProjection','FinalGatherXpReceipt','FinalGatherXpWire','FinalPhysicalStageScope','NativeCaptureBallStock','NativeCaptureStockReceipt','NativeCaptureSupplyProjection','NativeGatherCallback','NativeGatherProjection','NativeStormfernObserver','NativeStormfernProjection','Stage33CookPaidReceipt','Stage33GatherContinuityReceipt','Stage33LockbankPaidReceipt','Stage33WorkshopPaidReceipt','WorkshopAdmission','WorkshopNativeProjection','WorkshopProgress')

def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def run(inputs,out,java,gametest=None):
    inputs=inputs.resolve(strict=True);out=out.resolve()
    need(not out.exists() and 'mods' not in out.parts,'new isolated test output required')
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
    root=Path(__file__).resolve().parent;source=root/'OriginsStarterProfessionGameTest.java'
    sources=[source,*[W/'economy/native/workshop'/f'{name}.java' for name in WORKSHOP]]
    tracked=[*sources,Path(__file__).resolve()]
    source_hashes={p.relative_to(W).as_posix():h(p.read_bytes()) for p in tracked}
    modules=[]
    with ZipFile(paths['fabric']) as z:
        for name in ('fabric-api-base','fabric-data-attachment-api-v1'):
            p=out/(name+'.jar');p.write_bytes(z.read('META-INF/jars/'+name+'-0.116.19.jar'));modules.append(p)
    cp=os.pathsep.join(map(str,(remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*modules,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_starter_profession_test_only','version':'1.0.0','name':'ORIGINS native starter profession stock GameTest','environment':'server','entrypoints':{'fabric-gametest':['origins.workshop.OriginsStarterProfessionGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    with ZipFile(mods/'origins-starter-profession-fixture-only.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta))
        for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25583\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==len(EXPECTED) and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'one or more real GameTests did not pass; inspect XML/log')
    import re
    sample=re.compile(r'ORIGINS_STARTER_STOCK_GAME_TEST realm=(\d) grade=(\d) tool=([0-9a-f]{64}) output=([0-9a-f]{64}) stock=1; detached projection only$')
    samples=[]
    for line in log.read_text().splitlines():
        if 'ORIGINS_STARTER_STOCK_GAME_TEST ' in line:
            m=sample.search(line);need(m is not None,'malformed real stock projection sample')
            realm,grade,tool,output=m.groups();samples.append(dict(realm=int(realm),grade=int(grade),tool=tool,output=output,stock=1))
    expected={1:'08b1a3bc6a455d40bab0c33e0ec61a588fea1299d55aaac0c7fcc26bb35ca3fa',2:'04dc94f206c23954f721662b8556e99ed36cc145f352f0e2735de1a4fc885de0',3:'f016e12b60579c4abad9603e4acccfa3fc8e743ec903402447d36731dbba8a7d'}
    need(len(samples)==3 and {(a['realm'],a['grade'],a['output']) for a in samples}=={(r,r,v) for r,v in expected.items()} and len({a['tool'] for a in samples})==3,'exact actual native stock grade/realm sample drift')
    receipt={'schema':'origins/starter-profession-stock-gametest/2','actualFabricGameTestServerExecuted':True,'tests':sorted(names),'sourceFiles':source_hashes,'stockInteractionEntityActualRecord':True,'actualNativeRegistryProjection':True,'threeRealms':True,'gradeCases':[1,2,3],'duplicateIssueAndHarvestRefused':True,'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'fixtureJarSha256':h((mods/'origins-starter-profession-fixture-only.jar').read_bytes()),'officialSourcePins':PINS,'samples':sorted(samples,key=lambda a:a['realm']),'productionRuntimeMounted':False,'nativeAuthenticationObserved':False,'nativeOwnerFreezeOrPaidPayoutObserved':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
