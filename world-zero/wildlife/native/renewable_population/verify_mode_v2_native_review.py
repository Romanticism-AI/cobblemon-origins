"""Pinned official Minecraft/Fabric/Cobblemon mode V2 source compile,
real offline Mixin transform and detached native/Python durable wire checks.
Never boots Minecraft, mounts a candidate, signs a production key or connects a client.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,re,subprocess,sys
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[2];REPO=WORLD.parent
sys.path.insert(0,str(WORLD/'fishing/native/settlement'))
from compile_rebuilt_reference import PINS,KOTLIN,REMAPPER

def h(path):return sha256(path.read_bytes()).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)

def verify(base,java):
    artifacts={k:base/(k+'.jar') for k in PINS}
    for k,p in artifacts.items():need(h(p)==PINS[k],'wrong pinned native input '+k)
    with TemporaryDirectory(prefix='origins-mode-v2-native-review-') as t:
        root=Path(t);libs=root/'libs';libs.mkdir();fabric=root/'fabric';fabric.mkdir();classes=root/'classes';classes.mkdir();source=root/'src';source.mkdir()
        with ZipFile(artifacts['loader']) as z:
            for cfg in json.loads(z.read('fabric-installer.json'))['libraries']['common']:
                _,a,v=cfg['name'].split(':');p=base/'loader-libs'/f'{a}-{v}.jar';need(h(p)==cfg['sha256'],'wrong exact loader library');(libs/p.name).write_bytes(p.read_bytes())
        with ZipFile(artifacts['mojang']) as z:
            (root/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for entry in z.namelist():
                if entry.startswith('META-INF/libraries/') and entry.endswith('.jar'):
                    p=libs/Path(entry).name;need(not p.exists(),'ambiguous exact official library');p.write_bytes(z.read(entry))
        with ZipFile(artifacts['fabric']) as z:
            for n in z.namelist():
                if n.startswith('META-INF/jars/') and n.endswith('.jar'):
                    p=fabric/Path(n).name;need(not p.exists(),'ambiguous released Fabric child');p.write_bytes(z.read(n))
        with ZipFile(artifacts['cobblemon']) as z:
            with ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as kz:
                (root/'kotlin.jar').write_bytes(kz.read('META-INF/jars/kotlin-stdlib-2.2.20.jar'))
        need(h(root/'kotlin.jar')==KOTLIN,'wrong exact released Kotlin')
        (root/'RemapOnly.java').write_text(REMAPPER)
        def cp(*paths):return os.pathsep.join(map(str,(*paths,*sorted(libs.glob('*.jar')))))
        def run(cmd,**kw):return subprocess.run(cmd,cwd=root,check=True,stdout=sys.stderr,timeout=180,**kw)
        def capture(cmd):return subprocess.check_output(cmd,cwd=root,text=True,stderr=subprocess.STDOUT,timeout=120)
        vm=[java,'-Xmx600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2']
        run([*vm,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(artifacts['loader'],artifacts['intermediary']),str(root/'RemapOnly.java')])
        native=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        need(native.is_file(),'official intermediary remap missing')
        overlay=root/'access-overlay.jar'
        # Exact shipped native Cobblemon access wideners; needed by detached
        # stock registries, not a game launch or arbitrary permission changes.
        run([*vm,'-cp',cp(artifacts['loader']),str(HERE.parent/'frostpine_defense/offline/FrostpineOfflineAccess.java'),str(native),str(artifacts['cobblemon']),str(overlay)])
        # Isolated package sourcepath indexed by exact FQN; no wildcard
        # compiling unrelated proposals or mixing duplicate classes.
        indexed={}
        for p in WORLD.rglob('*.java'):
            if p.is_symlink():continue
            m=re.search(r'^\s*package\s+([A-Za-z0-9_.]+)\s*;',p.read_text(),re.M)
            if m is None:continue
            fqn=m.group(1)+'.'+p.stem;need(fqn not in indexed,'duplicate native source FQN '+fqn);indexed[fqn]=p
            dst=source.joinpath(*m.group(1).split('.'),p.name);dst.parent.mkdir(parents=True,exist_ok=True);dst.symlink_to(p.resolve())
        # All new current V2 sources and their real compiled dependency closure
        # (including exact Stage33 owner-freeze, native store and battle code).
        owner=WORLD/'qa/native/private_lifecycle'
        v2=sorted(HERE.glob('Mode*.java'))+sorted(HERE.glob('Full43*.java'))+sorted(HERE.glob('Woodland43*.java'))+sorted((HERE/'mixin').glob('Mode*.java'))+[HERE/'offline/ModeCaptureSpawnTransformCheck.java']+[owner/'Stage33OwnerFreezeHooks.java']+sorted((owner/'mixin').glob('Stage33Owner*.java'))+[owner/'offline/Stage33OwnerFreezeTransformCheck.java']
        need(len(v2)>=25,'missing exact V2 native source closure')
        typed_cp=cp(native,root/'kotlin.jar',artifacts['cobblemon'],artifacts['loader'],*sorted(fabric.glob('*.jar')))
        run([*vm,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-sourcepath',str(source),'-cp',typed_cp,'-d',str(classes),*map(str,v2)])
        staged=HERE/'staging/mode-v2-private';manifest=json.loads((staged/'fabric.mod.json').read_text());runtime_cfg=json.loads((staged/'origins.mode-v2-private.OFF.mixins.json').read_text())
        need(manifest['version']=='0.0.0-off' and manifest['environment']=='server' and manifest['entrypoints']=={'main':['origins.nativeproof.ModeV2FabricEntrypoint']} and runtime_cfg['plugin']=='origins.nativeproof.ModeV2DeploymentMixinPlugin' and manifest['mixins']==['origins.mode-v2-private.OFF.mixins.json'],'wrong staged private OFF metadata')
        config=HERE/'offline/origins.mode-capture-spawn.offline-test.mixins.json';(classes/config.name).write_bytes(config.read_bytes())
        owner_cfg=owner/'offline/origins.stage33-owner-freeze.offline-test.mixins.json';(classes/owner_cfg.name).write_bytes(owner_cfg.read_bytes())
        fixture_cp=cp(classes,overlay,native,root/'kotlin.jar',artifacts['cobblemon'],artifacts['loader'],*sorted(fabric.glob('*.jar')))
        results={}
        # Actual code-source JAR gate in fresh detached JVMs. Synthetic
        # operator keys are test-local; no Fabric entrypoint/server launched.
        gatejar=root/'candidate-gate-probe.jar'
        run([*vm,'-m','jdk.jartool/sun.tools.jar.Main','--create','--file',str(gatejar),'-C',str(classes),'.','-C',str(staged),'fabric.mod.json','-C',str(staged),'origins.mode-v2-private.OFF.mixins.json'])
        deployment=root/'signed-deployment-fixture';deployment.mkdir()
        run([*vm,'-ea','-cp',fixture_cp,'origins.nativeproof.ModeV2DeploymentPermitTest','emit',str(deployment),str(gatejar)])
        props=['-Dorigins.modev2.private=true','-Dorigins.modev2.config='+str(deployment/'config'),'-Dorigins.modev2.world='+str(deployment/'world'),'-Dorigins.modev2.operatorKey='+str(deployment/'operator.pub')]
        command=[*vm,*props,'-ea','-cp',cp(gatejar,overlay,native,root/'kotlin.jar',artifacts['cobblemon'],artifacts['loader'],*sorted(fabric.glob('*.jar'))),'origins.nativeproof.ModeV2DeploymentPermitTest']
        good=capture([*command,'probe-on']).strip();need('PASS' in good,'actual independently signed candidate JAR gate')
        sig=deployment/'config/deployment.sig';tampered=bytearray(sig.read_bytes());tampered[0]^=1;sig.write_bytes(tampered)
        denied=capture([*command,'probe-off']).strip();need('PASS' in denied,'actual candidate JAR gate failed closed')
        results['deploymentJarGate']=good+'\n'+denied
        for name in ('ModeCaptureNativeObserverTest','ModeCaptureMissInventoryTest','ModeV2NativeControlTest','ModeCaptureOnlineStoreWitnessTest','ModeV2DeploymentPermitTest','Full43NativeInventoryTest','Woodland43NativeInventoryTest','Full43RuntimeCodeWitnessTest'):
            out=capture([*vm,'-ea','-cp',fixture_cp,'origins.nativeproof.'+name]);need('PASS' in out,'exact native detached fixture missing '+name);results[name]=[x for x in out.splitlines() if 'PASS' in x][-1]
        py=HERE.parents[1]/'renewable_population'
        # Output exact cross-language canonical/HMAC structural P/B/ordinary wires.
        for name,script in [('ModeCaptureSpawnProofTest','verify_mode_capture_spawn_wire.py'),('ModeOrdinaryV2ProofTest','verify_mode_ordinary_v2_wire.py')]:
            out=capture([*vm,'-ea','-cp',fixture_cp,'origins.nativeproof.'+name,'emit']);file=root/(name+'.txt');file.write_text(out)
            results[name]=capture([sys.executable,str(py/script),str(file)]).strip()
        for script in ('verify_mode_v2_worker_roundtrip.py','verify_mode_capture_save_roundtrip.py','verify_mode_v2_control_frame.py'):
            results[script]=capture([sys.executable,str(py/script),fixture_cp]).strip();need('PASS' in results[script],'missing actual cross-process wire '+script)
        sp=root/'preview-source';ev=root/'preview-evidence';sp.mkdir(mode=0o700);ev.mkdir(mode=0o700)
        serial=capture([*vm,'-ea','-cp',fixture_cp,'origins.nativeproof.ModeCapturePaidPreviewTest',str(sp),str(ev)]).strip().splitlines()[-1]
        record=json.loads((ev/(serial+'.receipt')).read_bytes())
        proof=json.dumps(['ORIGINS-STAGE33-MODE-CAPTURE-NATIVE-PAID-PREVIEW-V1',record['fields']],sort_keys=True,separators=(',',':')).encode('ascii')
        import hmac
        need(sha256(proof).hexdigest()==serial and hmac.compare_digest(hmac.digest(b'P'*32,proof,'sha256'),bytes.fromhex(record['nativeTag'])),'actual separate native preview source wire mismatch')
        results['nativePreview']='PASS exact detached native preview worker source/HMAC'
        transformed=root/'transformed';transformed.mkdir()
        results['mixin']=capture([*vm,'-ea','-cp',fixture_cp,'ModeCaptureSpawnTransformCheck',str(transformed)]).strip()
        results['bytecode']=capture([sys.executable,str(HERE/'offline/verify_mode_capture_spawn_transform.py'),str(transformed),'--java',java]).strip()
        combined=root/'combined';combined.mkdir()
        results['combinedMixin']=capture([*vm,'-ea','-cp',fixture_cp,'Stage33OwnerFreezeTransformCheck',str(combined),'capture-combined']).strip()
        results['combinedBytecode']=capture([sys.executable,str(owner/'offline/verify_stage33_owner_freeze_transform.py'),str(combined),'--java',java]).strip()
        # Real Python v7/v9 stock/shared journals + complete V2 source/retire
        # tests; combined repo must actually run both suites, not skip them.
        env=dict(os.environ,PYTHONPATH=os.pathsep.join(map(str,(WORLD/'economy',WORLD/'runtime',py))),ORIGINS_MISSED_NATIVE_CP=fixture_cp)
        result=subprocess.check_output([sys.executable,'-m','unittest','-v','test_mode_capture_stock_join','test_mode_capture_missed_return','test_mode_v2_native_control','test_mode_v2_drain','test_mode_capture_online_saved.Online','test_mode_ordinary_online_saved.Online'],cwd=py,env=env,text=True,stderr=subprocess.STDOUT,timeout=120)
        need('OK' in result and 'skipped' not in result and 'test_actual_v9_native_debit_durable_after_detached_source_removed' in result and 'test_actual_v9_return_settlement_and_distinct_missed_retirement' in result,'actual stock V2 integration suite not fully executed')
        results['actualStockAndControl']=result.strip()
        return dict(schema='origins/mode-v2-native-source-review-off/1',inputs={k:h(p) for k,p in artifacts.items()},officialDerived=h(native),sources={p.relative_to(REPO).as_posix():h(p) for p in v2},tests=results,serverStarted=False,clientStarted=False,hostRegistered=False,nativeGameplayProven=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('--java',default='java');a=p.parse_args();print(json.dumps(verify(a.inputs.resolve(),a.java),indent=2))
