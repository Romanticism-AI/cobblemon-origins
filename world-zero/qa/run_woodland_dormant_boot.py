"""Actual zero-client dedicated Fabric/Cobblemon compatibility of exact Woodland.
New isolated fixture only, all production ORIGINS sources and native hosts OFF.
No player login, no public server, no modification of any prior world.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import gzip,json,os,re,shutil,socket,subprocess,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W),str(W/'platform'),str(W/'wildlife/native/renewable_population'),str(W/'fishing/native/settlement')]
from build_exploration_save import serialize,root
from export_minecraft import make_preset
from canonical_arrival import ARCHIVE
from verify_woodland43_native_prerequisite import review,java_maps
from verify_full43_native_prerequisite import java_maps as provider_maps
from compile_rebuilt_reference import PINS
from run_alpha_onboarding_headless import Console,ALL,ABSENT_OBJECTIVE,ABSENT_SCORE
from run_private_five_fields_fabric import check_loaded
WORLD='ORIGINS-Private-Rehearsal'
def h(b):return sha256(b).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def metadata(pack_names):
    need(len(pack_names)==44 and len(set(pack_names))==44 and pack_names[0]=='ORIGINS-World-Zero-1.21.1.zip','exact core and 43 source files only')
    x,y,z=ARCHIVE
    data=dict(DataVersion=3955,version=19133,LevelName='ORIGINS | Woodland Dormant Compatibility',Version={'Name':'1.21.1','Id':3955,'Snapshot':False,'Series':'main'},GameType=2,Difficulty=0,difficultyLocked=True,allowCommands=False,initialized=True,hardcore=False,WasModded=False,SpawnX=x,SpawnY=y,SpawnZ=z,Time=6000,DayTime=6000,LastPlayed=0,DragonFight={'NeedsStateScanning':True,'DragonKilled':False,'PreviouslyKilled':False},GameRules={'spawnRadius':'0','doMobSpawning':'false','doDaylightCycle':'false','doWeatherCycle':'false','doFireTick':'false'},DataPacks={'Enabled':['vanilla']+['file/'+n for n in pack_names],'Disabled':[]},WorldGenSettings={'seed':0,'generate_features':False,'bonus_chest':False,'dimensions':make_preset()['dimensions']})
    return gzip.compress(root([serialize('Data',data)]),mtime=0)
def run(inputs,bundle,core,geometry,config,out,java,accept_eula_for_this_fixture):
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
    (world/'level.dat').write_bytes(metadata(names))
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
    cfg['enableSpawning']=False;(out/'config/cobblemon').mkdir(parents=True);(out/'config/cobblemon/main.json').write_text(json.dumps(cfg,indent=2)+'\n')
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
    p.add_argument('--java',default='java');p.add_argument('--accept-eula-for-this-fixture',action='store_true');print(json.dumps(run(**vars(p.parse_args())),sort_keys=True,indent=2))
