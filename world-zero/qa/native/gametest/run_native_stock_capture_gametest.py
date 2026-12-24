"""Actual stock native Pokémon capture and save on isolated Fabric/Cobblemon.
No mixin/runtime mount, authenticated owner, production world or reward.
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
EXPECTED={'originsnativestockcapturegametest.rattatastockcaptureandprimarysave','originsnativestockcapturegametest.stockuncatchabledeniesactualprojectile','originsstockpopulationregistrygametest.stockpopulationregistry'}
def h(raw):return sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def inspect_saved(root,line):
    from uuid import UUID
    sys.path.insert(0,str(W/'wildlife/renewable_population'))
    from mode_capture_saved_absence import storage_roster,members,mon_id,verify_member,exact_entity_region
    from saved_absence import read,MAX_NBT,roster,region_scan,MAX_REGION,_finger
    owner,pokemon,entity,projectile,species,level=line.split('ORIGINS_STOCK_CAPTURE_SAVED ',1)[1].split()
    owner,pokemon,entity,projectile=[UUID(x).hex for x in (owner,pokemon,entity,projectile)]
    need(len({owner,pokemon,entity,projectile})==4,'capture identities alias')
    primary=storage_roster(root);need(all((owner,k) in primary for k in ('playerpartystore','pcstore')),'native owner primary pair absent')
    matched=[];seen=set();pins={}
    for (acct,kind),name in sorted(primary.items()):
        raw=read(root,name,MAX_NBT);pins[name]=h(raw)
        for loc,d in members(raw,kind):
            uid=mon_id(d).hex;need(uid not in seen and uid!=entity,'duplicate storage UUID or entity alias');seen.add(uid)
            if uid==pokemon:
                need(acct==owner and loc=='PARTY','wrong native captured owner/location')
                verify_member(d,{'species':species,'level':int(level),'capture_actor':owner},loc)
                matched.append(loc)
    need(matched==['PARTY'],'actual native captured specimen not uniquely saved')
    entities=roster(root);regions={};total=0;empty=0
    for name in sorted(entities):
        path=root/name
        expected=h(path.read_bytes())
        count,_,_=exact_entity_region(root,name,{bytes.fromhex(entity),bytes.fromhex(pokemon)},expected)
        total+=count;regions[name]=expected
        if expected==h(b''):empty+=1
    need(total>0,'empty native world entity region export')
    return {'owner':owner,'pokemon':pokemon,'entity':entity,'projectile':projectile,'species':species,'level':int(level),'location':'PARTY','actualPrimaryStorageSha256':pins,'entityRegionSha256':regions,'entityChunks':total,'emptyEntityRegionPlaceholders':empty}
def inspect_population(log,jar):
    policy=json.loads((W/'qa/evidence/Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json').read_text())
    rows=[r for r in policy['rows'] if r['disposition']=='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE']
    actual={}
    for line in log.splitlines():
        if 'ORIGINS_STOCK_POPULATION ' not in line:continue
        p=line.split('ORIGINS_STOCK_POPULATION ',1)[1].split(' ',5);species='cobblemon:'+p[0]
        need(species not in actual and all(x in ('true','false') for x in p[1:5]),'ambiguous stock species readback')
        actual[species]=dict(zip(('willDefendSelf','willFlee','willDefendOwner','fightsMelee'),[x=='true' for x in p[1:5]]))|{'nativeBehaviours':p[5]}
    need(len(rows)==40 and len(actual)==24 and set(actual)=={r['species'] for r in rows},'native selected stock species census incomplete')
    with ZipFile(jar) as z:
        for species,a in actual.items():
            names=[n for n in z.namelist() if n.startswith('data/cobblemon/species/') and n.endswith('/'+species.split(':')[1]+'.json')]
            need(len(names)==1,'ambiguous released species file');raw=z.read(names[0]);r=json.loads(raw)
            selected=[x for x in rows if x['species']==species]
            need(all(x['nativeSpeciesSha256']==h(raw) for x in selected),'selected native species hash differs')
            a.update({'stockCatchRate':r['catchRate'],'nativeSpeciesSha256':h(raw),'selectedSites':[{'slot':x['slot'],'realm':x['realm'],'family':x['family'],'level':x['level'],'characterLevelFloor':x['characterLevelFloor'],'regionalMilestoneFloor':x['regionalMilestoneFloor'],'authoredTemperament':x['canonicalPlacement']['temperament']} for x in selected]})
    return actual
def run(inputs,out,java,gametest,dependency_classes):
    inputs=inputs.resolve(strict=True);out=out.resolve();dependency_classes=dependency_classes.resolve(strict=True)
    need((dependency_classes/'origins').is_dir(),'exact prior native dependency classes')
    dep_files={p.relative_to(dependency_classes).as_posix():p for p in sorted((dependency_classes/'origins').rglob('*.class'))};need(0<len(dep_files)<=10000,'bounded native dependency class tree')
    dep_hashes={n:h(p.read_bytes()) for n,p in dep_files.items()}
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
    source=Path(__file__).resolve().parent/'OriginsNativeStockCaptureGameTest.java'
    sources=[source,source.with_name("OriginsStockPopulationRegistryGameTest.java")]
    proof_sources=[*sources,Path(__file__).resolve(),W/"wildlife/renewable_population/mode_capture_saved_absence.py",W/"qa/evidence/Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json"]
    source_hashes={p.relative_to(W).as_posix():h(p.read_bytes()) for p in proof_sources}
    cp=os.pathsep.join(map(str,(remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,dependency_classes,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_stock_capture_fixture','version':'1.0.0','name':'ORIGINS exact stock capture fixture','environment':'server','entrypoints':{'fabric-gametest':['origins.nativeproof.OriginsNativeStockCaptureGameTest','origins.nativeproof.OriginsStockPopulationRegistryGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    with ZipFile(mods/'origins-stock-capture-fixture.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta))
        actual={p.relative_to(classes).as_posix():p for p in sorted(classes.rglob('*.class'))}
        for n,p in sorted((dep_files|actual).items()):z.write(p,n)
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25633\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==3 and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'actual native stock capture GameTest refused')
    expected="ORIGINS_STOCK_CAPTURE_SAVED "
    samples=[x for x in log.read_text().splitlines() if expected in x]
    need(len(samples)==1 and 'ORIGINS_STOCK_UNCATCHABLE PASS' in log.read_text(),'missing actual stock capture controls')
    saved=inspect_saved(out/"world",samples[0])
    population=inspect_population(log.read_text(),paths["cobblemon"])
    need(source_hashes=={p.relative_to(W).as_posix():h(p.read_bytes()) for p in proof_sources},'source changed during GameTest')
    need(dep_hashes=={n:h(p.read_bytes()) for n,p in dep_files.items()},'dependency class tree changed during GameTest')
    receipt={'schema':'origins/native-stock-capture-gametest/1','actualGameTestServerExecuted':True,'tests':sorted(names),'nativeCaptureProof':samples[0],'savedNativePrimaryProof':saved,'actualStockPopulationDefaults':population,'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'sourceFiles':source_hashes,'dependencyClassesSha256':h(json.dumps(dep_hashes,sort_keys=True,separators=(',',':')).encode()),'dependencyClasses':len(dep_hashes),'officialSourcePins':PINS,'actualStockCaptureFixtureOnly':True,'nativeAuthenticationObserved':False,'productionRuntimeMounted':False,'resourceCreditsAuthorized':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path,required=True);p.add_argument('--dependency-classes',type=Path,required=True);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
