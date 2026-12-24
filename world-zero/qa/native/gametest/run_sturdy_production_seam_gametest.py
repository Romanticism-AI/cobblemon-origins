"""Run isolated actual Cobblemon stock sleep predecessor fixture.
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
GAME_TEST='e1f490b31ee11026be2d3922b28edd0e2bc83af49b458c90619edeaf1b4532fb'
EXPECTED={'originssturdyproductionseamgametest.actualrequiredunarmedproductionseam'}
def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def run(inputs,out,java,gametest,detached_classes):
    inputs=inputs.resolve(strict=True);out=out.resolve()
    need(not out.exists() and 'mods' not in out.parts,'new isolated test output required')
    out.mkdir(mode=0o700);paths={k:inputs/(k+'.jar') for k in PINS}
    for key,path in paths.items():need(h(path.read_bytes())==PINS[key],'wrong input '+key)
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
    source=Path(__file__).resolve().parent/'OriginsSturdyProductionSeamGameTest.java'
    sources=[source,Path(__file__).resolve().parent/'OriginsSturdyFinalLossGameTest.java',W/'wildlife/bond/root_policy/CorrectedSturdyDamageHook.java',W/'wildlife/bond/root_policy/mixin/CorrectedSturdyFinalLossMixin.java',W/'wildlife/bond/root_policy/NativeCorrectedSturdy.java',W/'wildlife/bond/root_policy/CorrectedSturdyChargeBridge.java',W/'wildlife/bond/root_policy/CorrectedSturdyChargeLedger.java',Path(__file__).resolve().parent/'OriginsSturdyFinalLossFixtureMixin.java',W/'wildlife/bond/root_policy/NativeSturdyFinalLossPolicy.java',W/'wildlife/bond/root_policy/RootBondPolicy.java']
    config=Path(__file__).resolve().parent/'origins.sturdy-final-loss-fixture.mixins.json'
    prod=W/'wildlife/bond/root_policy/staging/sturdy/origins.corrected-sturdy.offline-test.mixins.json'
    detached_classes=detached_classes.resolve(strict=True);need(detached_classes.is_dir(),'actual detached class directory required')
    encoded=sorted(detached_classes.rglob('*.class'));need((detached_classes/'origins/partybond/root/PrivateNativeCombatInputGate.class').is_file() and encoded,'exact detached actual classes missing')
    class_tree=h('\n'.join(p.relative_to(detached_classes).as_posix()+':'+h(p.read_bytes()) for p in encoded).encode())
    source_hashes={p.relative_to(W).as_posix():h(p.read_bytes()) for p in [*sources,config,prod,Path(__file__).resolve()]}
    cp=os.pathsep.join(map(str,(detached_classes,remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_sturdy_production_seam_fixture','version':'1.0.0','name':'ORIGINS class guard transform fixture','environment':'server','mixins':[prod.name,config.name],'entrypoints':{'fabric-gametest':['origins.partybond.root.OriginsSturdyProductionSeamGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    with ZipFile(mods/'origins-sturdy-production-seam-fixture.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta));z.write(prod,prod.name);z.write(config,config.name)
        current={p.relative_to(classes).as_posix() for p in classes.rglob('*.class')}
        for p in encoded:
            n=p.relative_to(detached_classes).as_posix()
            if n not in current:z.write(p,n)
        for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25623\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1200m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==1 and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'actual class guard transform GameTest refused')
    samples=[json.loads(x.split('ORIGINS_STURDY_NATIVE_FINAL_LOSS ',1)[1]) for x in log.read_text().splitlines() if 'ORIGINS_STURDY_NATIVE_FINAL_LOSS {' in x]
    expected=dict(nativeStockHp=0,fixtureSturdyHp=2,nativeAbsorptionBefore=3,nativeAbsorptionAfter=0,nativeAbsorbedNonlethalHp=1,nativeNonlethalHp=3,nativeTotemHp=1,fixtureOnly=True,selectedBondAuthenticated=False)
    need(samples==[expected] and any('ORIGINS_STURDY_REQUIRED_TRANSFORM' in x for x in log.read_text().splitlines()),'actual required transform and fixture missing')
    need(source_hashes=={p.relative_to(W).as_posix():h(p.read_bytes()) for p in [*sources,config,prod,Path(__file__).resolve()]},'source changed during GameTest')
    receipt={'schema':'origins/native-sturdy-production-seam-gametest/1','actualGameTestServerExecuted':True,'tests':sorted(names),'stockTransformProof':samples[0],'actualProductionMixinTransformed':True,'detachedRuntimeClassTreeSha256':class_tree,'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'sourceFiles':source_hashes,'officialSourcePins':PINS,'nativeSelectedSturdyObserved':False,'nativeAuthenticationObserved':False,'productionRuntimeMounted':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path,required=True);p.add_argument('--detached-classes',type=Path,required=True);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
