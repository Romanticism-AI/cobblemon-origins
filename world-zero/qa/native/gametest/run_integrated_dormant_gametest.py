"""Run an isolated joint native transform GameTest.
The detached OFF review class export is compile-only: all sealed OFF review classes and configured native Mixin transforms are packaged. No production entrypoint,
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
EXPECTED={'originsintegrateddormantgametest.allrequirednativeseams','originsintegrateddormantgametest.unmountedstockworldandplayer','originsintegrateddormantgametest.noauthordinarycoexistencemarkerroutes'}
def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def run(inputs,out,java,compile_reference,sealed_source,gametest=None,allow_mixed_source_preview=False):
    inputs=inputs.resolve(strict=True);out=out.resolve()
    need(not out.exists() and 'mods' not in out.parts,'new isolated test output required')
    compile_reference=compile_reference.resolve(strict=True);manifest_path=compile_reference/'review-class-manifest.json';manifest_raw=manifest_path.read_bytes();ref=json.loads(manifest_raw)
    need(ref['schema']=='origins/detached-native-compiled-class-review/1' and ref['actualNativeInputs']==PINS and ref['runtimeActivated'] is False and ref['nativeClientObserved'] is False,'exact OFF compile-reference receipt required')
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

    root=Path(__file__).resolve().parent;source=root/'OriginsIntegratedDormantGameTest.java'
    sealed_source=sealed_source.resolve(strict=True)
    mismatch=[]
    for key,expected in ref['sourceFiles'].items():
        src=sealed_source/key
        if not src.is_file() or h(src.read_bytes())!=expected:mismatch.append(key)
    need(not mismatch or allow_mixed_source_preview,'OFF reference differs from sealed source; explicit mixed-source preview only')
    config_paths=(
        'qa/native/private_lifecycle/offline/origins.stage33-owner-freeze.offline-test.mixins.json',
        'qa/native/private_lifecycle/staging/workshop-executor/origins.workshop-executor.private.mixins.json',
        'qa/native/private_lifecycle/staging/plain-executor/origins.plain-executor.private.mixins.json',
        'wildlife/native/renewable_population/offline/origins.corrected-origin.offline-test.mixins.json',
        'wildlife/native/renewable_population/offline/origins.corrected-mode-coexistence.offline-test.mixins.json',
        'wildlife/native/renewable_population/offline/origins.corrected-population-temperament.offline-test.mixins.json',
        'fishing/native/settlement/offline/origins.corrected-fishing-bite.offline-test.mixins.json',
        'wildlife/native/renewable_population/staging/corrected_guardian_class/origins.corrected-guardian-class.private.mixins.json',
        'wildlife/native/renewable_population/staging/corrected_selected_guardian/origins.corrected-selected-guardian.private.mixins.json',
        'wildlife/native/renewable_population/staging/field/origins.corrected-field.offline-test.mixins.json',
        'wildlife/native/renewable_population/staging/retaliation/origins.corrected-field-retaliation.offline-test.mixins.json',
        'wildlife/bond/root_policy/staging/guard/origins.corrected-class-guard.offline-test.mixins.json',
        'wildlife/bond/root_policy/staging/sturdy/origins.corrected-sturdy.offline-test.mixins.json',
        'economy/native/workshop/offline/origins.capture-stock-production.offline-test.mixins.json',
        'economy/native/workshop/offline/origins.capture-nursery.offline-test.mixins.json',
        'economy/native/workshop/offline/origins.capture-nursery-terrain.offline-test.mixins.json',
        'equipment/native/offline/origins.corrected-equipment-carrier.offline-test.mixins.json',
        'equipment/native/offline/origins.corrected-physical-gear-custody.offline-test.mixins.json',
        'equipment/native/offline/origins.corrected-gear-death.offline-test.mixins.json',
        'equipment/native/offline/origins.corrected-presentation-status.offline-test.mixins.json',
        'equipment/native/offline/origins.corrected-hud-outbound.offline-test.mixins.json',
        'qa/native/gametest/origins.signature-visual-transform-fixture.mixins.json',
    )
    configs={Path(k).name:(sealed_source/k).read_bytes() for k in config_paths}
    configs['origins.guardian-selected-markers.test.mixins.json']=json.dumps({'required':True,'minVersion':'0.8.7','package':'origins.nativeproof.mixin','compatibilityLevel':'JAVA_21','mixins':['GuardianSelectedChallengeGuardMixin','GuardianSelectedDamageGuardMixin'],'injectors':{'defaultRequire':1}}).encode()
    mixins=set();extra_sources=[]
    for name,raw in configs.items():
        cfg=json.loads(raw)
        for key in ('mixins','server'):
            for entry in cfg.get(key,[]):
                binary=cfg['package']+'.'+entry
                need(binary not in mixins,'duplicate mixin '+binary)
                candidates=[p for p in sealed_source.rglob(entry+'.java') if ('package '+cfg['package']+';') in p.read_text()]
                need(len(candidates)==1,'missing exact sealed mixin '+binary)
                extra_sources.extend(candidates)
                mixins.add(binary)
    extra_sources.append(sealed_source/"wildlife/native/renewable_population/CorrectedOrdinaryCoexistence.java")
    additional_mismatch=[p.relative_to(sealed_source).as_posix() for p in extra_sources if ref['sourceFiles'].get(p.relative_to(sealed_source).as_posix())!=h(p.read_bytes())]
    need(not additional_mismatch or allow_mixed_source_preview,'native transform sources are not exact compiled reference')
    cp=os.pathsep.join(map(str,(compile_reference,remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),str(source),*map(str,extra_sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_integrated_dormant_test_only','version':'1.0.0','name':'ORIGINS integrated dormant native GameTest','environment':'server','entrypoints':{'fabric-gametest':['origins.nativeproof.OriginsIntegratedDormantGameTest']},'mixins':sorted(configs),'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    import re
    with ZipFile(mods/'origins-integrated-dormant-test-only.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta))
        for name,raw in configs.items():z.writestr(name,raw)
        override={p.relative_to(classes).as_posix() for p in classes.rglob('*.class')}
        for key in sorted(actual-override):
            if not re.search(r'(?:Test|Fixture|Audit|TransformCheck)(?:\$[^/]+)?\.class$',key):z.write(compile_reference/key,key)
        for file in classes.rglob('*.class'):z.write(file,file.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25591\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==len(EXPECTED) and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'one or more real GameTests did not pass; inspect XML/log')

    need('ORIGINS_INTEGRATED_DORMANT_MARKERS 39' in log.read_text(errors='replace'),'native marker count did not match fixture')
    receipt={'schema':'origins/native-integrated-dormant-gametest/1','actualGameTestServerExecuted':True,'allRequiredMarkers':39,'ordinaryMarkerRoutesNoAuth':5,'jointMixins':sorted(mixins),'configs':{k:h(v) for k,v in configs.items()},'additionalSealedSourceFiles':{str(p.relative_to(sealed_source)):h(p.read_bytes()) for p in extra_sources},'classReferenceSourceExact':not mismatch and not additional_mismatch,'mixedSourcePreview':bool(mismatch or additional_mismatch),'compileReferenceSourceMismatches':sorted(set(mismatch+additional_mismatch)),'nativePrivateRuntimeActivated':False,'nativeAuthenticatedClientObserved':False,'alphaReady':False,'tests':sorted(names),'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gameTestJarSha256':GAME_TEST,'compileReferenceManifestSha256':h(manifest_raw),'fixtureJarSha256':h((mods/'origins-integrated-dormant-test-only.jar').read_bytes()),'runnerSourceSha256':h(Path(__file__).read_bytes()),'fixtureSourceSha256':h(source.read_bytes()),'officialSourcePins':PINS}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--compile-reference',type=Path,required=True);p.add_argument('--sealed-source',type=Path,required=True);p.add_argument('--gametest',type=Path);p.add_argument('--allow-mixed-source-preview',action='store_true');a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
