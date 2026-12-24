"""Run isolated guardian stock victory absence Fabric GameTests with only their test fixture.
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
EXPECTED={'originsguardianvictoryabsencegametest.morainepairvictoryabsence'}
PAIR='ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1'
SOLO='cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09'

def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def run(inputs,out,java,gametest=None,heap_mib=950):
    need(type(heap_mib)is int and 600<=heap_mib<=950,'bounded isolated native fixture heap')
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
    root=Path(__file__).resolve().parent;native=W/'wildlife/native'
    source=root/'OriginsGuardianVictoryAbsenceGameTest.java'
    sources=[source,native/'GuardianSelectedSpecimenFactory.java',native/'GuardianSelectedNativeGuard.java',native/'renewable_population/mixin/GuardianSelectedChallengeGuardMixin.java',native/'renewable_population/mixin/GuardianSelectedDamageGuardMixin.java',native/'GuardianLoadoutObservation.java',native/'guardian_generated/GuardianLoadoutSpec.java']
    sources += [native/(name+'.java') for name in ('GuardianChoiceAI', 'GuardianEvidence', 'GuardianMultiApprovalProvider', 'GuardianMultiArena', 'GuardianMultiChoiceAI', 'GuardianMultiDamageMixin', 'GuardianMultiEvidence', 'GuardianMultiFaintMixin', 'GuardianMultiHealMixin', 'GuardianMultiHpBoundary', 'GuardianMultiInstalledWorldTrust', 'GuardianMultiInstructionMixin', 'GuardianMultiLateInstalledWorldTrust', 'GuardianMultiNativeBridge', 'GuardianMultiPrivateHost', 'GuardianMultiReviewReceipt', 'GuardianMultiReviewSpool', 'GuardianMultiRoster', 'GuardianMultiSeatAuthority', 'GuardianMultiSession', 'GuardianMultiSetterMixin', 'GuardianMultiSignedDraft', 'GuardianProposalStartGate', 'GuardianReedglassCurrentPairReview', 'GuardianSoloDamageEvidence', 'GuardianStage33BalanceDraft', 'GuardianStage33LowerRealmPairReview', 'GuardianTactics', 'ReceiptAuthority', 'Stage33EggContactWitness', 'Stage33EggEventExporter', 'Stage33NativeEventSpool', 'Stage33PairGuardianEventExporter', 'Stage33ReturnEventExporter', 'Stage33ReturnPathWitness', 'Stage33SoloGuardianEventExporter', 'Stage33SurveyProgressWitness')]
    sources += [native/"renewable_population"/(name+".java") for name in ("Full43NativeRoster","Woodland43NativeRoster")]
    sources += [native/(name+'.java') for name in ('GuardianSelectedNativeScope','GuardianSelectedChoiceAI','GuardianStage33LaterSelectionReview','GuardianStage33SoloSelectionReview')]
    sources += [native/'renewable_population'/(name+'.java') for name in ('FiftyRegionalAdmission','FiftyStage33Roster','FiftyStage33NativeInventory')]
    sources += [native/'GuardianSelectedInterruption.java',native/'GuardianSelectedIdleAbsence.java']
    tracked=[*sources,Path(__file__).resolve()]
    source_hashes={p.relative_to(W).as_posix():h(p.read_bytes()) for p in tracked}
    cp=os.pathsep.join(map(str,(remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_guardian_victory_absence_test_only','version':'1.0.0','name':'ORIGINS selected guardian battle fixture','environment':'server','mixins':['origins-guardian-selected-fixture.mixins.json','origins-guardian-hp-fixture.mixins.json'],'entrypoints':{'fabric-gametest':['origins.nativeproof.OriginsGuardianVictoryAbsenceGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    pair=(W/'encounters/native_pair/stage33-nine-guardian-development-selection.json').read_bytes();solo=(W/'encounters/native_pair/stage33-six-accessible-solo-development-selection.json').read_bytes();need(h(pair)==PAIR and h(solo)==SOLO,'changed selected corpus')
    with ZipFile(mods/'origins-guardian-victory-absence-test-only.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta));z.writestr('origins-guardian-selected-fixture.mixins.json',json.dumps({'required':True,'package':'origins.nativeproof.mixin','compatibilityLevel':'JAVA_21','mixins':['GuardianSelectedChallengeGuardMixin','GuardianSelectedDamageGuardMixin'],'injectors':{'defaultRequire':1}}));z.writestr('origins-guardian-hp-fixture.mixins.json',json.dumps({'required':True,'package':'origins.nativeproof.guardianmixins','compatibilityLevel':'JAVA_21','mixins':['GuardianMultiDamageMixin','GuardianMultiHealMixin','GuardianMultiSetterMixin','GuardianMultiInstructionMixin','GuardianMultiFaintMixin'],'injectors':{'defaultRequire':1}}));z.writestr('origins-selected-pair.json',pair);z.writestr('origins-selected-solo.json',solo)
        for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25603\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,f'-Xmx{heap_mib}m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=450)
    need(report.is_file(),'native GameTest did not produce XML (exit '+str(result.returncode)+')')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==len(EXPECTED) and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'native guardian GameTest or clean shutdown failed (exit '+str(result.returncode)+'); inspect XML/log')
    lines=[line.split('ORIGINS_GUARDIAN_VICTORY_ABSENCE ',1)[1] for line in log.read_text().splitlines() if 'ORIGINS_GUARDIAN_VICTORY_ABSENCE ' in line]
    need(len([x for x in lines if x.startswith('COMPLETE ')])==1,'missing exact stock native victory')
    import re
    sys.path[:0]=[str(W/'encounters'),str(W/'runtime'),str(W/'encounters/native_pair')]
    from selected_ordinary_saved_absence import entity_roster,read,region_scan,MAX_NBT,MAX_REGION,decode,field
    natural=[x for x in lines if x.startswith('NATURAL ')]
    need(len(natural)==1 and (nm:=re.fullmatch(r'NATURAL tick=([0-9]+) victory=([0-9]+) absent=(true|false) guardianLoaded=(true|false) supportLoaded=(true|false)',natural[0])) is not None and int(nm.group(1))-int(nm.group(2))>=60,'exact stock post-victory natural absence observation required')
    saved=[x for x in lines if x.startswith('SAVED ')]
    need(len(saved)==1 and re.fullmatch(r'SAVED tick=[0-9]+ ids=\[[0-9a-f, -]+\] exact=true',saved[0]) is not None,'missing actual native save witness')
    at=int(saved[0].split()[1].split('=')[1]);ids={bytes.fromhex(x.replace('-','')) for x in saved[0].split('ids=[',1)[1].split(']',1)[0].split(', ')}
    need(len(ids)==4,'exact four native entity/Pokémon IDs')
    live=out/'world';paths,dirs=entity_roster(live);level=read(live,'level.dat',MAX_NBT);data=field(decode(level),'Data',10);saved_time=field(data,'Time',4)
    later=[x for x in lines if x.startswith('LATER_SAVED ')]
    need(len(later)==1 and (m:=re.fullmatch(r'LATER_SAVED tick=([0-9]+) originalFlush=([0-9]+) exact=true',later[0])) is not None and int(m.group(2))==at and int(m.group(1))>at,'missing actual later native save witness')
    need(field(data,'DataVersion',3)==3955 and saved_time>=int(m.group(1))>at,'native final later saved clock not retained')
    scan=[]
    for n in sorted(paths):
        raw=read(live,n,MAX_REGION);chunks,count=region_scan(raw,n,ids);scan.append([n,chunks,count,h(raw)])
    need(bool(scan) and sum(x[1] for x in scan)>0,'actual saved entity region receipt required, not empty synthetic roster')
    need(source_hashes=={p.relative_to(W).as_posix():h(p.read_bytes()) for p in tracked},'source changed during GameTest')
    receipt={'schema':'origins/native-selected-guardian-victory-absence-gametest/1','actualGameTestServerExecuted':True,'tests':sorted(names),'lifecycle':lines,'pairSha256':PAIR,'soloSha256':SOLO,'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'sourceFiles':source_hashes,'officialSourcePins':PINS,'translatedGeometryFixtureOnly':True,'productionRuntimeMounted':False,'vanillaGameTestMockPlayer':True,'mockPlayerCount':2,'originalMockPlayerCount':2,'foreignMockPlayerCount':0,'nativePairContributionAuthorityMounted':False,'actualNativeOriginalPlayerRemovalObserved':False,'actualIrreversibleInterruptionObserved':False,'actualNativeVictoryObserved':True,'naturalStockAbsenceObserved':nm.group(3)=='true','nativeObservationTick':int(nm.group(1)),'nativeVictoryTick':int(nm.group(2)),'explicitIdleCleanupRequired':nm.group(3)=='false','actualDurableRetirementObserved':False,'actualNativeForcedSaveObserved':True,'actualNativeSavedAbsenceObserved':True,'nativeSavedClock':saved_time,'nativeFlushTick':at,'nativeEntityRegionScans':scan,'nativeEntityDirectories':sorted(dirs),'nativeLevelSha256':h(level),'nativeAuthenticationObserved':False,'nativeStockBattleObserved':True,'authenticatedGuardianPermitObserved':False,'nativeRewardObserved':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path);p.add_argument('--heap-mib',type=int,default=950);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
