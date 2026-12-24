"""Run isolated exact six selected class/support stock ground contact seams.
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
EXPECTED={'originsselectedfieldgroundcontactgametest.actualsixnoaifieldgroundcontacts'}
POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
BODY='778f6e503274d3754abe459e4753406045e0f11f7f3fdaadaff76247ad2138b8'
SLOTS={'frostpine-hollow/bed-01','frostwillow-run-igglybuff/bed-01','reedlock-fen-floodgate/bed-01','reedwind-meadows-igglybuff/bed-01','cinderline-west-ash-fan-ekans/bed-01','emberthorn-wash-igglybuff/bed-01'}
def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def run(inputs,out,java,gametest,dependency_classes):
    dependency_classes=dependency_classes.resolve(strict=True);need((dependency_classes/"origins").is_dir(),"exact previous native class directory")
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
    source=Path(__file__).resolve().parent/'OriginsSelectedFieldGroundContactGameTest.java'
    base=W/'wildlife/native/renewable_population';sources=[source,base/'CorrectedPopulationGroundContact.java']
    source_hashes={p.relative_to(W).as_posix():h(p.read_bytes()) for p in [*sources,Path(__file__).resolve()]}
    cp=os.pathsep.join(map(str,(remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,dependency_classes,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_selected_field_ground_contact_fixture','version':'1.0.0','name':'ORIGINS selected six field grounding fixture','environment':'server','entrypoints':{'fabric-gametest':['origins.nativeproof.OriginsSelectedFieldGroundContactGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    with ZipFile(mods/'origins-selected-field-ground-contact-fixture.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta))
        policy=(W/'qa/evidence/Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json').read_bytes();body=(W/'qa/evidence/Dec22-Corrected-Woodland-Ordinary-Body-Floor-OFF.json').read_bytes()
        need(h(policy)==POLICY and h(body)==BODY,'wrong exact selected field policy/body array');z.writestr('field-selected-policy.json',policy);z.writestr('field-selected-body.json',body)
        for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25650\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1000m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==1 and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'actual selected field native ground contact GameTest refused')
    samples=[x.split('ORIGINS_SELECTED_FIELD_CONTACT ',1)[1] for x in log.read_text().splitlines() if 'ORIGINS_SELECTED_FIELD_CONTACT ' in x]
    need(len(samples)==6 and {s.split()[0] for s in samples}==SLOTS and all('groundedAfter=true rawExact=true nativeIdentity=true unchangedPoseHp=true markerAliasDenied=true' in s for s in samples),'missing actual six selected field ground samples')
    need(source_hashes=={p.relative_to(W).as_posix():h(p.read_bytes()) for p in [*sources,Path(__file__).resolve()]},'source changed during GameTest')
    receipt={'schema':'origins/native-selected-field-ground-contact-gametest/1','actualGameTestServerExecuted':True,'tests':sorted(names),'actualStockInsertionSamples':samples,'actualFieldPolicySha256':POLICY,'actualBodyFloorSha256':BODY,'actualStageInstallation':False,'nativeRosterRepinned':False,'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'sourceFiles':source_hashes,'officialSourcePins':PINS,'nativeFieldAbilityObserved':False,'nativeAuthenticationObserved':False,'productionRuntimeMounted':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path,required=True);p.add_argument('--dependency-classes',type=Path,required=True);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
