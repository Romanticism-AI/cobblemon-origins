"""Run an isolated official Fabric GameTest server with only the test fixture.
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
EXPECTED={'originsnativesmoke.nativefloorandstocksupply','originsnativesmoke.threerealmstockwildentities','originscapturenurserygametest.nativeapricornpaletteandattachment','originscapturenurserygametest.nativeapricornlootandregrowth','originscapturenurserygametest.nativeapricornsupportrupture','originsfielddamagegametest.fielddamageisseparatefrompokemonhp','originsfielddamagegametest.strongestslowandexactexpiry','originsdropgametest.nativealldropcarriers','originsdropgametest.nativedropplacementandentityroundtrip','originsstockbalancegametest.articunostockfieldcurve','originsstockbalancegametest.zapdosstockfieldcurve','originsstockbalancegametest.moltresstockfieldcurve'}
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
    root=Path(__file__).resolve().parent;source=root/'OriginsNativeSmoke.java'
    sources=[source,root/'OriginsCaptureNurseryGameTest.java',root/'OriginsFieldDamageGameTest.java',W/'wildlife/bond/root_policy/NativeWildDamageEvidence.java',W/'wildlife/bond/root_policy/NativeF023SlowLeaseBank.java',W/'wildlife/bond/root_policy/NativeExactMovementSlow.java',root/'OriginsDropGameTest.java',W/'wildlife/native/drop_grant/CorrectedDropBook.java',W/'wildlife/native/drop_grant/CorrectedDropInventory.java',root/'OriginsStockBalanceGameTest.java',W/'wildlife/bond/root_policy/CorrectedCombatBaseCurve.java']
    cp=os.pathsep.join(map(str,(remap,paths['cobblemon'],paths['loader'],out/'kotlin.jar',gametest,*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*map(str,sources)],cwd=out,check=True,timeout=60)
    mods=out/'mods';mods.mkdir()
    for name,path in [('fabric-api.jar',paths['fabric']),('cobblemon.jar',paths['cobblemon']),('fabric-gametest-api-v1.jar',gametest)]:shutil.copyfile(path,mods/name)
    meta={'schemaVersion':1,'id':'origins_native_smoke_test_only','version':'1.0.0','name':'ORIGINS native GameTest smoke fixture','environment':'server','entrypoints':{'fabric-gametest':['origins.gametest.OriginsNativeSmoke','origins.gametest.OriginsCaptureNurseryGameTest','origins.partybond.root.OriginsFieldDamageGameTest','origins.wilddrops.OriginsDropGameTest','origins.partybond.root.OriginsStockBalanceGameTest']},'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-gametest-api-v1':'2.0.6+6fc22b9919','cobblemon':'1.8.4'}}
    with ZipFile(mods/'origins-native-smoke-test-only.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(meta))
        book=W/'wildlife/corrected-drop-book-153.json';raw=book.read_bytes();need(h(raw)=='62ea5870a6dd47bcb9774e74cf80bc4fe894a56ddbd8c648490a9b7636d35893','wrong exact native drop book');z.writestr('origins-corrected-drop-book-153.json',raw)
        curve=W/'wildlife/bond/root_policy/corrected_combat_base_curve.tsv';raw=curve.read_bytes();need(h(raw)=='4ef162d3051330a0d676602b3c903c33b329e2a02156663b62260c02c1a8bd8c','wrong exact candidate curve');z.writestr('origins-corrected-combat-base-curve.tsv',raw)
        for p in sorted(classes.rglob('*.class')):z.write(p,p.relative_to(classes).as_posix())
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25579\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    report=out/'gametest.xml';log=out/'native-gametest.log'
    with log.open('xb') as stream:
        result=subprocess.run([java,'-Xmx1600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric-api.gametest.report-file='+str(report),'-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdout=stream,stderr=subprocess.STDOUT,timeout=260)
    need(report.is_file(),'native GameTest did not produce XML')
    cases=ET.parse(report).getroot().findall('.//testcase');names={c.get('name') for c in cases}
    need(result.returncode==0 and len(cases)==len(EXPECTED) and names==EXPECTED and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'one or more real GameTests did not pass; inspect XML/log')
    samples=[json.loads(line.split('ORIGINS_FIELD_SAMPLE ',1)[1]) for line in log.read_text().splitlines() if 'ORIGINS_FIELD_SAMPLE {' in line]
    species={'Articuno':'cobblemon:swinub','Zapdos':'cobblemon:spearow','Moltres':'cobblemon:numel'}
    need(len(samples)==12 and {(a['realm'],a['species'],a['level']) for a in samples}=={(realm,pk,lvl) for realm,pk in species.items() for lvl in (1,3,6,10)},'native stock calibration samples absent or aliased')
    need(all(a['mockStockAttackOnly'] is True and a['hpIv']==15 and a['hpEv']==0 and a['nominalBMilliHp']==3000+250*(a['level']-1) and a['fieldLossHp']>0 and a['pokemonHpBefore']==a['pokemonHpAfter'] for a in samples),'native stock calibration invalid')
    receipt={'schema':'origins/native-gametest-smoke/1','actualGameTestServerExecuted':True,'stockCobblemonEntityInsertionObserved':True,'stockSupplyRegistryObserved':True,'stockRecipeCraftAndMissingMaterialRefusalObserved':True,'nativeEntityNbtRoundTripObserved':True,'tests':sorted(names),'reportSha256':h(report.read_bytes()),'logSha256':h(log.read_bytes()),'gametestJarSha256':GAME_TEST,'sourceSha256':h(source.read_bytes()),'sourceFiles':{p.relative_to(W).as_posix():h(p.read_bytes()) for p in sources},'stockApricornNativeStateAndHarvestObserved':True,'originsFieldDamageReadbackObserved':True,'originsNativeStrongestSlowExpiryObserved':True,'originsNativeDropBookRegistryObserved':True,'stockBalanceSamples':sorted(samples,key=lambda a:(a['realm'],a['level'])),'stockBalanceRatified':False,'dropBookSha256':'62ea5870a6dd47bcb9774e74cf80bc4fe894a56ddbd8c648490a9b7636d35893','officialSourcePins':PINS,'productionRuntimeMounted':False,'nativeAuthenticationObserved':False,'alphaReady':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',default='java');p.add_argument('--gametest',type=Path);a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
