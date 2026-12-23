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
EXPECTED={'originsfieldretaliationfencegametest.orphanblocked','originsfieldretaliationfencegametest.ordinarystockunchanged'}
def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def run(inputs,out,java,gametest,compile_reference):
    inputs=inputs.resolve(strict=True);out=out.resolve()
    need(not out.exists() and 'mods' not in out.parts,'new isolated test output required')
    compile_reference=compile_reference.resolve(strict=True);ref_raw=(compile_reference/'review-class-manifest.json').read_bytes();ref=json.loads(ref_raw)
    actual={p.relative_to(compile_reference).as_posix() for p in compile_reference.rglob('*.class')}
    need(ref['runtimeActivated'] is False and ref['nativeClientObserved'] is False and ref['actualNativeInputs']==PINS and actual==set(ref['classFiles']) and all(h((compile_reference/n).read_bytes())==v for n,v in ref['classFiles'].items()),'exact OFF compile reference class integrity')
    out.mkdir(mode=0o700);paths={k:inputs/(k+'.jar') for k in PINS}
    for key,path in paths.items():need(h(path.read_bytes())==PINS[key],'wrong input '+key)
    gametest=gametest.resolve(strict=True);need(h(gametest.read_bytes())==GAME_TEST,'wrong game test jar')
    libs=out/'libs';libs.mkdir();loader_libs=inputs/'loader-libs'
    with ZipFile(paths['loader']) as z:deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
    selected=[]
    for d in deps:
        _,name,version=d['name'].split(':');name=name+'-'+version+'.jar';raw=(loader_libs/name).read_bytes();need(h(raw)==d['sha256'],'wrong loader lib '+name);p=libs/name;p.write_bytes(raw);selected.append(p)
    with ZipFile(paths['fabric']) as z:
        for name in z.namelist():
            if name.startswith('META-INF/jars/') and name.endswith('.jar') and any(Path(name).name.startswith(k) for k in ('fabric-api-base-','fabric-lifecycle-events-v1-')):
                (libs/Path(name).name).write_bytes(z.read(name))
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
    source=Path(__file__).resolve().parent/'OriginsFieldRetaliationFenceGameTest.java'
    d=W/'wildlife/native/renewable_population'
    sources=[source,d/'CorrectedFieldCombatHost.java',d/'CorrectedFieldCombatMailbox.java',d/'CorrectedFieldRetaliation.java',d/'mixin/CorrectedFieldRetaliationMixin.java']
    config=d/'staging/retaliation/origins.corrected-field-retaliation.offline-test.mixins.json'
    source_hashes={p.relative_to(W).as_posix():h(p.read_bytes()) for p in [*sources,config,Path(__file__).resolve()]}
    cp=os.pathsep.join(map(str,(compile_reference,remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_field_retaliation_fence_fixture','version':'1.0.0','name':'ORIGINS class guard transform fixture','environment':'server','mixins':[config.name],'entrypoints':{'fabric-gametest':['origins.nativeproof.OriginsFieldRetaliationFenceGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    with ZipFile(mods/'origins-field-retaliation-fence-fixture.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta));z.write(config,config.name)
        import re
        override={p.relative_to(classes).as_posix() for p in classes.rglob('*.class')}
        for name in sorted(actual-override):
            if not re.search(r'(?:Test|Fixture|Audit|TransformCheck)(?:\$[^/]+)?\.class$',name):z.write(compile_reference/name,name)
        for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25643\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1200m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==2 and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'actual class guard transform GameTest refused')
    samples=[json.loads(x.split('ORIGINS_FIELD_RETALIATION_FENCE ',1)[1]) for x in log.read_text().splitlines() if 'ORIGINS_FIELD_RETALIATION_FENCE {' in x]
    need(len(samples)==2 and {x['markedOrphan'] for x in samples}=={True,False} and all(x['actualStockTryAttack'] and x['nativeMeleeMarkerMounted'] and not x['authenticatedFieldAdmission'] and (not x['accepted'] and x['actualHpAfter']==x['actualHpBefore'] if x['markedOrphan'] else x['accepted'] and x['actualHpAfter']<x['actualHpBefore']) for x in samples),'actual orphan melee fence/ordinary AI result missing')
    need(source_hashes=={p.relative_to(W).as_posix():h(p.read_bytes()) for p in [*sources,config,Path(__file__).resolve()]},'source changed during GameTest')
    receipt={'schema':'origins/native-field-retaliation-fence-gametest/1','actualGameTestServerExecuted':True,'tests':sorted(names),'stockTransformProof':samples,'compileReferenceSha256':h(ref_raw),'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'sourceFiles':source_hashes,'officialSourcePins':PINS,'nativeFieldAdmissionObserved':False,'nativeAuthenticationObserved':False,'productionRuntimeMounted':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path,required=True);p.add_argument('--compile-reference',type=Path,required=True);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
