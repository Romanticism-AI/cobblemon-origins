"""Actual zero-client dedicated Fabric/Cobblemon compatibility of exact Woodland.
New isolated fixture only, all production ORIGINS sources and native hosts OFF.
No player login, no public server, no modification of any prior world.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import gzip,json,os,re,shutil,socket,subprocess,sys
from io import BytesIO
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W),str(W/'platform'),str(W/'wildlife/native/renewable_population'),str(W/'fishing/native/settlement')]
from build_exploration_save import serialize,root
from export_minecraft import make_preset
from canonical_arrival import ARCHIVE
from verify_woodland43_native_prerequisite import review,java_maps
from verify_full43_native_prerequisite import java_maps as provider_maps
from compile_rebuilt_reference import PINS,REMAPPER,KOTLIN
from run_alpha_onboarding_headless import Console,ALL,ABSENT_OBJECTIVE,ABSENT_SCORE
from run_private_five_fields_fabric import check_loaded
WORLD='ORIGINS-Private-Rehearsal'
def h(b):return sha256(b).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def metadata(pack_names,curated=False):
    need(len(pack_names)==44 and len(set(pack_names))==44 and pack_names[0]=='ORIGINS-World-Zero-1.21.1.zip','exact core and 43 source files only')
    x,y,z=ARCHIVE
    data=dict(DataVersion=3955,version=19133,LevelName='ORIGINS | Woodland Dormant Compatibility',Version={'Name':'1.21.1','Id':3955,'Snapshot':False,'Series':'main'},GameType=2,Difficulty=0,difficultyLocked=True,allowCommands=False,initialized=True,hardcore=False,WasModded=False,SpawnX=x,SpawnY=y,SpawnZ=z,Time=6000,DayTime=6000,LastPlayed=0,DragonFight={'NeedsStateScanning':True,'DragonKilled':False,'PreviouslyKilled':False},GameRules={'spawnRadius':'0','doMobSpawning':'false','doDaylightCycle':'false','doWeatherCycle':'false','doFireTick':'false'},DataPacks={'Enabled':['vanilla']+['file/'+n for n in pack_names],'Disabled':[]},WorldGenSettings={'seed':0,'generate_features':False,'bonus_chest':False,'dimensions':make_preset()['dimensions']})
    if curated:data['GameRules']['randomTickSpeed']='0'
    return gzip.compress(root([serialize('Data',data)]),mtime=0)
def compile_probe(inputs,out,java):
    stage=out/'probe-compile';stage.mkdir();libs=stage/'libs';libs.mkdir()
    with ZipFile(inputs/'loader.jar') as z:deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
    for d in deps:
        _,name,version=d['name'].split(':');name=name+'-'+version+'.jar';raw=(inputs/'loader-libs'/name).read_bytes();need(h(raw)==d['sha256'],'wrong official probe dependency');(libs/name).write_bytes(raw)
    with ZipFile(inputs/'mojang.jar') as z:
        (stage/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
        for name in z.namelist():
            if name.startswith('META-INF/libraries/') and name.endswith('.jar'):
                dest=libs/Path(name).name;need(not dest.exists(),'duplicate official library');dest.write_bytes(z.read(name))
    with ZipFile(inputs/'fabric.jar') as z:
        for name in ('fabric-api-base','fabric-lifecycle-events-v1'):
            (stage/(name+'.jar')).write_bytes(z.read('META-INF/jars/'+name+'-0.116.19.jar'))
    with ZipFile(inputs/'cobblemon.jar') as z,ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as k:
        raw=k.read('META-INF/jars/kotlin-stdlib-2.2.20.jar');need(h(raw)==KOTLIN,'exact Kotlin probe dependency');(stage/'kotlin.jar').write_bytes(raw)
    (stage/'RemapOnly.java').write_text(REMAPPER)
    cp=os.pathsep.join(map(str,sorted(libs.glob('*.jar'))))
    subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',os.pathsep.join((str(inputs/'loader.jar'),str(inputs/'intermediary.jar'),cp)),'RemapOnly.java'],cwd=stage,check=True,timeout=120)
    remap=stage/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
    source=W/'qa/native/gametest/OriginsCuratedBootProbe.java';classes=stage/'classes';classes.mkdir()
    cp=os.pathsep.join(map(str,(remap,inputs/'cobblemon.jar',inputs/'loader.jar',stage/'kotlin.jar',stage/'fabric-api-base.jar',stage/'fabric-lifecycle-events-v1.jar',*sorted(libs.glob('*.jar')))))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),str(source)],cwd=stage,check=True,timeout=60)
    target=out/'mods/origins-curated-boot-probe-only.jar'
    files=sorted(classes.rglob('*.class'));need([x.relative_to(classes).as_posix() for x in files]==['origins/gametest/OriginsCuratedBootProbe.class'],'unexpected test-only class roster')
    with ZipFile(target,'x') as z:
        z.writestr('fabric.mod.json',json.dumps(dict(schemaVersion=1,id='origins_curated_boot_probe_only',version='1.0.0',environment='server',entrypoints={'server':['origins.gametest.OriginsCuratedBootProbe']},depends={'minecraft':'1.21.1','fabricloader':'0.20.1','cobblemon':'1.8.4'})))
        for f in files:z.write(f,f.relative_to(classes).as_posix())
    return dict(sourceSha=h(source.read_bytes()),testOnlyJarSha=h(target.read_bytes()))
def run(inputs,bundle,core,geometry,config,out,java,accept_eula_for_this_fixture,curated_policy=False):
    need(accept_eula_for_this_fixture,'explicit disposable test EULA consent required')
    inputs=inputs.resolve(strict=True);bundle=bundle.resolve(strict=True);core=core.resolve(strict=True);geometry=geometry.resolve(strict=True);config=config.resolve(strict=True);out=out.resolve()
    need(not out.exists() and not out.is_symlink(),'fresh disposable fixture required')
    before={str(p):h(p.read_bytes()) for p in (bundle,core,geometry)}
    source=review(bundle,core,geometry,W/'qa/evidence')
    _,_,providers,_=provider_maps();_,pins,regions=java_maps()
    names=[core.name,*sorted(providers)]
    need(core.name=='ORIGINS-World-Zero-1.21.1.zip' and source['orderedFilePacks']==['file/'+n for n in names],'wrong exact ordered file pack source')
    for key,pin in PINS.items():need(h((inputs/(key+'.jar')).read_bytes())==pin,'wrong official input '+key)
    out.mkdir(mode=0o700);world=out/WORLD;(world/'region').mkdir(parents=True);(world/'datapacks').mkdir()
    (world/'level.dat').write_bytes(metadata(names,curated_policy))
    (world/'datapacks'/core.name).write_bytes(core.read_bytes())
    with ZipFile(bundle) as z:
        for n,pin in providers.items():
            raw=z.read('REVIEW_ONLY/Providers/'+n);need(h(raw)==pin,'wrong provider bytes');(world/'datapacks'/n).write_bytes(raw)
    with ZipFile(geometry) as z:
        for n,pin in regions.items():
            raw=z.read('region/'+n);need(h(raw)==pin,'wrong exact native region');(world/'region'/n).write_bytes(raw)
    (out/'mods').mkdir()
    shutil.copyfile(inputs/'fabric.jar',out/'mods/fabric-api.jar');shutil.copyfile(inputs/'cobblemon.jar',out/'mods/cobblemon.jar')
    raw_config=config.read_bytes();need(h(raw_config)=='2a3718cdca8597748218f61d6efb73c51cdf59bcb450c2c7df3045c6c28e2d63','exact actual stock Cobblemon fixture config required');cfg=json.loads(raw_config);need(cfg.get('enableSpawning') is True,'expected actual stock Cobblemon test config')
    cfg['enableSpawning']=False
    if curated_policy:
        cfg['exportStarterConfig']=True
        cfg['maxPokemonLevel']=10
    (out/'config/cobblemon').mkdir(parents=True);(out/'config/cobblemon/main.json').write_text(json.dumps(cfg,indent=2)+'\n')
    probe=None
    if curated_policy:
        (out/'config/cobblemon/starters.json').write_text(json.dumps(dict(allowStarterOnJoin=False,promptStarterOnceOnly=True,useConfigStarters=True,starters=[]),indent=2)+'\n')
        probe=compile_probe(inputs,out,java)

    # Listening can only occur on loopback, no listed accounts, secure auth mandatory.
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    options={'server-ip':'127.0.0.1','server-port':str(port),'online-mode':'true','white-list':'true','enforce-whitelist':'true','enforce-secure-profile':'true','enable-command-block':'false','enable-rcon':'false','enable-query':'false','difficulty':'peaceful','gamemode':'adventure','force-gamemode':'true','level-name':WORLD,'max-players':'1','view-distance':'3','simulation-distance':'3','spawn-protection':'0','motd':'ORIGINS isolated zero-client test'}
    (out/'server.properties').write_text(''.join(f'{k}={v}\n' for k,v in options.items()));(out/'ops.json').write_text('[]');(out/'whitelist.json').write_text('[]')
    loader_libs=[]
    with ZipFile(inputs/'loader.jar') as z:deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
    for d in deps:
        _,artifact,version=d['name'].split(':');p=inputs/'loader-libs'/(artifact+'-'+version+'.jar');need(h(p.read_bytes())==d['sha256'],'wrong loader dependency');loader_libs.append(p)
    cp=os.pathsep.join(map(str,(inputs/'loader.jar',inputs/'intermediary.jar',*loader_libs)))
    eula=out/'eula.txt';eula.write_text('eula=true\n')
    proc=None;console=None;log=out/'native-dormant-boot.log'
    try:
        proc=subprocess.Popen([java,'-Xmx2100m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric.gameJarPath='+str(inputs/'mojang.jar'),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',bufsize=1)
        console=Console(proc)
        console.wait(lambda l:re.search(r'\bDone \([\d.]+s\)!',l),'private Woodland native startup',190)
        if curated_policy:
            observed=next((l for l in console.lines if 'ORIGINS_CURATED_BOOT {' in l),None)
            if observed is None:observed=console.wait(lambda l:'ORIGINS_CURATED_BOOT {' in l,'native curated config readback',20)
            flags=json.loads(observed.split('ORIGINS_CURATED_BOOT ',1)[1])
            need(flags==dict(players=0,cobblemonNatural=False,starterOnJoin=False,useConfigStarters=True,starterCategories=0,maxPokemonLevel=10,vanillaNatural='false',randomTickSpeed='0',weatherCycle='false'),'actual curated stock configuration differs')
            probe['actualNativeFlags']=flags
        console.send('datapack list enabled');line=console.wait(lambda l:'enabled:' in l and '[vanilla' in l,'actual loaded file packs',30)
        active=re.findall(r'\[file/([^\]]+?\.zip) \(world\)\]',line);need(active==names,'unexpected actual ordered file pack registry '+str(active))
        need('[fabric (Fabric mod)]' in line and '[cobblemon (Fabric mod)]' in line,'actual Fabric/Cobblemon native builtins not loaded')
        console.empty()
        gates={}
        for who,obj in ALL:
            value=console.score(who,obj);need(value==0 or value is None and ((who,obj) in ABSENT_OBJECTIVE or (who,obj) in ABSENT_SCORE),'unexpected active historical gate '+who+'/'+obj)
            gates[who+'/'+obj]=value
        need(console.score('#build','owz_state')==0,'historical core importer unexpectedly active')
        waypoints=json.loads((W/'qa/evidence/Dec23-Woodland-Native-Waypoint-Labels-OFF.json').read_text())['waypoints']
        witnesses={}
        for r in waypoints:
            x,y,z=r['feet'];witnesses[r['name']]={'anchor':[x,y,z],'chunk':[x//16,z//16],'blocks':[[x,y+k,z,b['Name']] for k,b in zip((-1,0,1),r['raw'])]}
        actual=check_loaded(console,witnesses)
        need(console.score('#build','owz_state')==0,'historical core changed during native witness checks');need({who+'/'+obj:console.score(who,obj) for who,obj in ALL}==gates,'dormant gate changed during actual native witness checks');console.empty()
        console.send('save-all flush');console.wait(lambda l:'Saved the game' in l,'save flush',45)
        console.send('stop');console.wait(lambda l:'All dimensions are saved' in l,'clean shutdown',60);need(proc.wait(timeout=30)==0,'nonzero shutdown')
        console.reader.join(timeout=3)
        bad=re.compile(r'failed to (?:load|parse).*?(?:function|data ?pack)|(?:function|data ?pack).*?failed to (?:load|parse)|couldn.t load data pack|unknown registry key',re.I)
        need(not any('joined the game' in l or bad.search(l) for l in console.lines),'player/pack loader rejection')
        need(not (world/'playerdata').exists() or not any((world/'playerdata').iterdir()),'player save unexpectedly created')
        need(json.loads((out/'ops.json').read_text())==[] and json.loads((out/'whitelist.json').read_text())==[],'admission changed')
        need({n:h((world/'datapacks'/n).read_bytes()) for n in names}=={core.name:pins['core'],**providers},'provider altered during boot')
        need(all(h(Path(p).read_bytes())==expected for p,expected in before.items()),'original inputs changed')
        receipt={'schema':'origins/woodland-native-dormant-boot/1','geometry':pins['geometry'],'packset':pins['providerPackset'],'sourceFiles':44,'actualLoadedFilePacks':active,'nativeRunningWorldObserved':True,'nativeWaypointReadbacks':len(actual),'nativeRawCells':63,'allGatesDormant':True,'nativeGateScoresBeforeAfter':gates,'joinedPlayers':0,'whitelistEmpty':True,'onlineMode':True,'loopbackOnly':True,'nativeHostRegistered':False,'actualAuthenticatedGameplay':False,'productionRuntimeMounted':False,'alphaReady':False,'nativeWitnesses':actual}
        if curated_policy:receipt['curatedPolicyReadback']=probe
        (out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');return receipt
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
        if console is not None:log.write_text('\n'.join(console.lines)+'\n')
        eula.unlink(missing_ok=True)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('inputs','bundle','core','geometry','config','out'):p.add_argument(n,type=Path)
    p.add_argument('--java',default='java');p.add_argument('--accept-eula-for-this-fixture',action='store_true');p.add_argument('--curated-policy',action='store_true');print(json.dumps(run(**vars(p.parse_args())),sort_keys=True,indent=2))
