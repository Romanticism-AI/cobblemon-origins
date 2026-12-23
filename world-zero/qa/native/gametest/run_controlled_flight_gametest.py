"""Run isolated controlled-flight Fabric GameTests with only their test fixture.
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
EXPECTED={'originscontrolledflightgametest.spearowcontrolledcircuitandlanding','originscontrolledflightgametest.spearowchangedcorridorfailsclosed','originscontrolledflightgametest.beldumnonwalkinghoverneverlands','originscontrolledflightgametest.rookideecontrolledhighlandlanding','originscontrolledflightgametest.dreepyshelteredhoverneverlands','originscontrolledflightgametest.dreepychangedshelterfailsclosed','originscontrolledflightgametest.misdreavusglaciercavityhoverneverlands','originscontrolledflightgametest.spearowpendingnativeassociationandnorearm'}
CORRIDOR='5dd1a5520ba17fb51498bfdbd978ddc6f0b987c04f27343dae261a0f5ee0c5ad'
HOVER='cd104eb92d7522512715c1e1942830d8f8d5bbd5d194e37c462d23b6dff962f1'
DREEPY='ec5c4e262e45c731f8e01b898f5d593b659faa836336643b4090e53c89bb50cc'
MISDREAVUS='6438fe1b97e4cce7756353259a9d0c117cdebba5bf5737a6693ce8f12efe52e4'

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
    root=Path(__file__).resolve().parent;native=W/'wildlife/native/renewable_population'
    source=root/'OriginsControlledFlightGameTest.java'
    sources=[source,native/'CorrectedNativeFlightMotion.java',*(native/'mixin'/('CorrectedFlight'+name+'Mixin.java') for name in ('Movement','Position','Battle','Damage'))]
    fixture=root/'controlled-flight-fixture'
    descriptors=[fixture/'fabric.mod.json',fixture/'origins-flight-fixture.mixins.json']
    tracked=[*sources,*descriptors,Path(__file__).resolve()]
    source_hashes={p.relative_to(W).as_posix():h(p.read_bytes()) for p in tracked}
    cp=os.pathsep.join(map(str,(remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    book=W/'qa/evidence/Dec22-Corrected-Woodland-Flight-Corridors-OFF.json'
    raw=book.read_bytes();need(h(raw)==CORRIDOR,'wrong exact flight corpus')
    hover=(W/'qa/evidence/Dec23-Beldum-Hover-Geometry-OFF.json').read_bytes();need(h(hover)==HOVER,'wrong exact nonwalking hover corpus')
    dreepy=(W/'qa/evidence/Dec23-Dreepy-Weatherhouse-Hover-Geometry-V2-OFF.json').read_bytes();need(h(dreepy)==DREEPY,'wrong exact sheltered hover corpus')
    misdreavus=(W/'qa/evidence/Dec23-Misdreavus-Rimeveil-Hover-Geometry-OFF.json').read_bytes();need(h(misdreavus)==MISDREAVUS,'wrong exact glacier cavity hover corpus')
    with ZipFile(mods/'origins-controlled-flight-fixture-only.jar','x') as z:
        for p in descriptors:z.write(p,p.name)
        z.writestr('origins-corrected-flight-corridors.json',raw)
        z.writestr('origins-corrected-beldum-hover.json',hover)
        z.writestr('origins-corrected-dreepy-hover.json',dreepy)
        z.writestr('origins-corrected-misdreavus-hover.json',misdreavus)
        for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25583\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==len(EXPECTED) and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'one or more real GameTests did not pass; inspect XML/log')
    samples=[json.loads(line.split('ORIGINS_FLIGHT_CIRCUIT ',1)[1]) for line in log.read_text().splitlines() if 'ORIGINS_FLIGHT_CIRCUIT {' in line]
    need(samples==[{'species':'cobblemon:spearow','level':2,'moves':107,'airCells':246,'rise':4.0,'landed':True,'fixtureOnly':True}],'native controlled circuit readback absent or altered')
    hover_samples=[json.loads(line.split('ORIGINS_HOVER_CIRCUIT ',1)[1]) for line in log.read_text().splitlines() if 'ORIGINS_HOVER_CIRCUIT {' in line]
    need(hover_samples==[{'species':'cobblemon:beldum','level':10,'moves':73,'airCells':163,'belowClearance':81,'rise':1.0,'landed':False,'fixtureOnly':True}],'native nonwalking hover circuit absent or altered')
    rookidee=[json.loads(line.split('ORIGINS_ROOKIDEE_CIRCUIT ',1)[1]) for line in log.read_text().splitlines() if 'ORIGINS_ROOKIDEE_CIRCUIT {' in line]
    need(rookidee==[{'species':'cobblemon:rookidee','level':9,'moves':92,'airCells':70,'rise':4.0,'landed':True,'fixtureOnly':True}],'native highland Rookidee circuit absent or altered')
    dreepy_samples=[json.loads(line.split('ORIGINS_DREEPY_CIRCUIT ',1)[1]) for line in log.read_text().splitlines() if 'ORIGINS_DREEPY_CIRCUIT {' in line]
    need(dreepy_samples==[{'species':'cobblemon:dreepy','level':10,'moves':43,'airCells':83,'belowClearance':37,'roofCells':14,'rise':1.0,'landed':False,'fixtureOnly':True}],'native sheltered Dreepy hover absent or altered')
    misdreavus_samples=[json.loads(line.split('ORIGINS_MISDREAVUS_CIRCUIT ',1)[1]) for line in log.read_text().splitlines() if 'ORIGINS_MISDREAVUS_CIRCUIT {' in line]
    need(misdreavus_samples==[{'species':'cobblemon:misdreavus','level':9,'moves':20,'airCells':40,'belowClearance':20,'roofCells':6,'rise':.5,'landed':False,'fixtureOnly':True}],'native glacier cavity Misdreavus hover absent or altered')
    holds=[line for line in log.read_text().splitlines() if 'ORIGINS_FLIGHT_HELD ' in line]
    need(len(holds)==2 and sum('actual loaded native flight corridor or landing support changed' in x for x in holds)==1 and sum('actual loaded native shelter roof changed' in x for x in holds)==1,'native changed geometry/shelter refusal absent or altered')
    need(source_hashes=={p.relative_to(W).as_posix():h(p.read_bytes()) for p in tracked},'source changed during GameTest')
    receipt={'schema':'origins/native-controlled-flight-gametest/1','actualGameTestServerExecuted':True,'actualControlledFlightCircuit':samples[0],'actualNonwalkingHoverCircuit':hover_samples[0],'actualHighlandFlightCircuit':rookidee[0],'actualShelteredHoverCircuit':dreepy_samples[0],'actualGlacierCavityHoverCircuit':misdreavus_samples[0],'actualChangedNativeShelterRoofHeldNoRetry':True,'actualChangedNativeCorridorHeldNoRetry':True,'nativePendingAssociationBeforeOneUseHandoffObserved':True,'nativeClosedOriginalRearmRefused':True,'actualMarkerBearingNativeDamageRefused':True,'stockMovementAndDirectPositionGuardObserved':True,'nativeDetachedPersistedMarkerAndIdentityObserved':True,'actualStockChallengeGuardMounted':True,'challengePacketAuthenticatedTestObserved':False,'tests':sorted(names),'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'sourceFiles':source_hashes,'corridorCorpusSha256':CORRIDOR,'hoverCorpusSha256':HOVER,'shelteredHoverCorpusSha256':DREEPY,'glacierCavityHoverCorpusSha256':MISDREAVUS,'officialSourcePins':PINS,'translatedGeometryFixtureOnly':True,'productionRuntimeMounted':False,'nativeAuthenticationObserved':False,'nativeFlightSpawnAuthorityApproved':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
