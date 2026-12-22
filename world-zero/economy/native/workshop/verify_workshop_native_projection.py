"""Pinned rebuild/compiler for Workshop native detached CAS ABI. Never run a server."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO

HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[2]
sys.path.insert(0,str(WORLD/'fishing'/'native'/'settlement'))
from compile_rebuilt_reference import REMAPPER,PINS,KOTLIN


def check(ok,msg):
    if not ok:raise ValueError(msg)


def sha(path):return sha256(path.read_bytes()).hexdigest()


def verify(inputs,java,review=None,physical_geometry=None,final_physical_packset=None,stormfern_marker_candidate=None):
    java_paths=tuple(sorted(HERE.glob('*.java')))+tuple(sorted((HERE/'mixin').glob('*.java')));compiled_source={p.name:sha(p) for p in java_paths};verifier_sha=sha(Path(__file__).resolve())
    python_paths=tuple(sorted((WORLD/'economy').glob('*.py')));python_source={p.name:sha(p) for p in python_paths}
    mojang,loader,intermediary=[(inputs/(n+'.jar')).resolve() for n in ('mojang','loader','intermediary')]
    fabric=(inputs/'fabric.jar').resolve();cobblemon=(inputs/'cobblemon.jar').resolve();check(sha(cobblemon)==PINS['cobblemon'],'exact released Cobblemon required for stock item native ABI')
    check(sha(fabric)==PINS['fabric'],'exact Fabric API required')
    for n,p in zip(('mojang','loader','intermediary'),(mojang,loader,intermediary),strict=True):
        check(sha(p)==PINS[n],f'exact {n} required')
    with TemporaryDirectory(prefix='workshop-native-projection-') as td:
        root=Path(td); libs=root/'libs'; libs.mkdir(); out=root/'classes';out.mkdir()
        with ZipFile(loader) as z:
            deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
        for r in deps:
            _,key,version=r['name'].split(':')
            n=f'{key}-{version}.jar'; p=inputs/'loader-libs'/n
            check(sha(p)==r['sha256'],'wrong loader dependency')
            (libs/n).write_bytes(p.read_bytes())
        with ZipFile(mojang) as z:
            (root/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for n in z.namelist():
                if n.startswith('META-INF/libraries/') and n.endswith('.jar'):
                    p=libs/Path(n).name; check(not p.exists(),'duplicate library')
                    p.write_bytes(z.read(n))
        attachment=root/'attachments.jar'
        with ZipFile(fabric) as z:attachment.write_bytes(z.read('META-INF/jars/fabric-data-attachment-api-v1-0.116.19.jar'))
        check(sha(attachment)=='be82f39308c882c8ba66944d20d55aac94807552a88e7d6794bb226b2c40d0f2','wrong attachment module')
        with ZipFile(cobblemon) as z,ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as k:
            kotlin=root/'kotlin.jar';kotlin.write_bytes(k.read('META-INF/jars/kotlin-stdlib-2.2.20.jar'))
        check(sha(kotlin)==KOTLIN,'exact released Kotlin library required')
        script=root/'RemapOnly.java';script.write_text(REMAPPER)
        libraries=sorted(libs.glob('*.jar'))
        def cp(*p):return os.pathsep.join(map(str,(*p,*libraries)))
        def native_cp(*p):return cp(*p,cobblemon,kotlin)
        subprocess.run([java,'-Xmx600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(loader,intermediary),str(script)],
            cwd=root,check=True,stdout=sys.stderr,timeout=100)
        runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',native_cp(runtime,attachment),'-d',str(out),*[str(p) for p in java_paths]],check=True,timeout=70,cwd=root)
        result=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopNativeProjectionTest'],cwd=root,text=True,timeout=70)
        check('PASS: 15 exact native outputs, 3 commercial grades, training exclusion, 41-slot projection and refusal matrix, closed host' in result,'native fixture failed')
        sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos')]
        from workshop_native_cas import native_output,ACTIVE
        import re
        raw=(WORLD/'profession_chains.json').read_bytes();data=json.loads(raw)
        found={(k,int(q)):digest for k,q,digest in re.findall(r'([a-z_]+),([123]),([0-9a-f]{64})',result)}
        expected={(k,q):native_output(k,q,data['items'][k]) for k in ACTIVE for q in (1,2,3)}
        check(found==expected,'native output fingerprints differ from exact recipe graph')
        samefile=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopFabricReceiptTest'],cwd=root,text=True,timeout=70)
        check('PASS: Fabric persistent same-file inventory/progress/nonce, missing/changed and hardlink refusal, no native live save' in samefile,'native same-file fixture failed')
        from workshop_native_cas import Progress
        from workshop_native_journal import progress_sha
        check('progress_zero='+progress_sha(Progress((0,)*3,(0,)*9,(0,)*3,())) in samefile,'native progress digest differs')
        admission=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopAdmissionTest'],cwd=root,text=True,timeout=40)
        check('PASS: three courts, fifteen barrier omissions, expiry/session/leave refusal, unresolved release fence' in admission,'native admission contract failed')
        field=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.FieldUseNativeProjectionTest'],cwd=root,text=True,timeout=70)
        check('PASS: exact native Speed I durations, active Speed refusal, exact repair tool and offhand decrement, closed host' in field,'native field-use fixture failed')
        from field_gather_wear import material_digest
        gathered={(k,int(q)):digest for k,q,digest in re.findall(r'gather_([a-z_]+),([123]),([0-9a-f]{64})',field)}
        check(gathered=={(k,q):material_digest(k,q) for k in ('frostpine_timber','blackglass_copper') for q in (1,2,3)},'native gathering commodity fingerprints differ')
        fieldSave=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.FieldUseFabricReceiptTest'],cwd=root,text=True,timeout=70)
        check('PASS: exact native same-file offhand/effect/wear/field marker, absent/mismatch/hardlink refusal, closed host' in fieldSave,'native field same-file fixture failed')
        fieldAdmission=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FieldUseAdmissionTest'],cwd=root,text=True,timeout=40)
        check('PASS: distinct field request codes, all barrier omissions, tick/leave/refusal and closed native host' in fieldAdmission,'native current field admission failed')
        finalScope=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FinalPhysicalStageScopeTest'],cwd=root,text=True,timeout=40)
        check('PASS exact signed 33 OFF scope' in finalScope,'final physical signed review scope failed')
        gatherXp=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.FinalGatherXpReceiptTest'],cwd=root,text=True,timeout=70)
        check('PASS exact 3 gathering XP curves/2163 states' in gatherXp,'final same-file gathering XP receipt failed')
        finalObs=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeFinalGatherObserverTest'],cwd=root,text=True,timeout=40)
        from final_gather_node_coordinator import event_id as final_event_id
        from uuid import UUID as FinalUUID
        final_ids=dict(re.findall(r'final_gather_event,([a-z_]+),([0-9a-f-]{36})',finalObs));check(len(final_ids)==6 and final_ids=={k:final_event_id(str(FinalUUID(int=1)),str(FinalUUID(int=2)),k,100) for k in final_ids},'final native gather event identity mismatch')
        firstService=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.FinalStarterServiceReceiptTest'],cwd=root,text=True,timeout=70)
        check('PASS native first-service all 91 tool wear/grade states' in firstService,'native first-service same-file fixture failed')
        captureStock=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureBallStockTest'],cwd=root,text=True,timeout=70);check('PASS native vanilla plain copper identities' in captureStock,'native capture stock identity test failed')
        captureProjection=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureSupplyProjectionTest'],cwd=root,text=True,timeout=70);check('PASS actual vanilla raw→plain copper detached refinement' in captureProjection,'native capture detached projection failed')
        captureReceipt=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureStockReceiptTest'],cwd=root,text=True,timeout=70)
        check('PASS stock receipt shared earned credit/revision' in captureReceipt,'capture stock shared receipt failed')
        captureHarvest=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureHarvestProjectionTest'],cwd=root,text=True,timeout=70)
        check('PASS exact native copper harvest stack-first' in captureHarvest,'capture harvest native projection failed')
        nurseryPalette=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureNurseryPaletteTest'],cwd=root,text=True,timeout=70)
        check('PASS exact native copper BlockState codec' in nurseryPalette,'capture nursery palette failed')
        nurserySites=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureNurserySiteTest'],cwd=root,text=True,timeout=40)
        check('exact three-realm native nursery' in nurserySites,'capture nursery shape failed')
        proof_dir=WORLD/'qa'/'evidence'
        ground=proof_dir/'Dec22-Capture-Nursery-Groundworks-OFF.json';layout=proof_dir/'Dec22-Capture-Nursery-Native-Palette-Plan-OFF.json'
        nurseryPlacement=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureNurseryPlacementTest',str(layout)],cwd=root,text=True,timeout=40)
        check('PASS exact groundworks-linked 15 native preflight plans' in nurseryPlacement,'native nursery placement preflight failed')
        nurseryProtection=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureNurseryProtectionTest',str(ground),str(layout)],cwd=root,text=True,timeout=40)
        check('PASS 122 exact reserved physical/future crop cells' in nurseryProtection,'native nursery guard coverage failed')
        stockWire=root/'native-capture-stock-wire.txt'
        stockWire.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureStockWireFixture'],cwd=root,text=True,timeout=70))
        stockWireEnv={**os.environ,'ORIGINS_CAPTURE_STOCK_JAVA_GOLDEN':str(stockWire)}
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_capture_stock_java_golden.py')],cwd=root,env=stockWireEnv,check=True,timeout=45)
        # Detached native barter, recurring common credit heads, actual
        # paid throw identity and credit-only return marker. No game boot.
        for klass,expected in (
            ('NativeCaptureBarterProjectionTest','PASS detached exact dual 4 Apricorn'),
            ('NativeCaptureBarterReceiptTest','PASS typed separate native barter side marker'),
            ('NativeCaptureStockV2ReceiptTest','PASS separate native v2 codec')):
            detached=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.'+klass],cwd=root,text=True,timeout=70)
            check(expected in detached,'native capture custody fixture failed '+klass)
        for py,klass,envkey in (
            ('test_capture_barter_java_golden.py','NativeCaptureBarterWireFixture','ORIGINS_CAPTURE_BARTER_JAVA_GOLDEN'),
            ('test_capture_stock_v2_java_golden.py','NativeCaptureStockV2WireFixture','ORIGINS_CAPTURE_STOCK_V2_JAVA_GOLDEN'),
            ('test_capture_stock_throw_correlation_java.py','NativeCaptureThrowCorrelationWireFixture','ORIGINS_CAPTURE_THROW_CORRELATION_JAVA_GOLDEN'),
            ('test_capture_stock_miss_return_java.py','NativeCaptureStockReturnWireFixture','ORIGINS_CAPTURE_MISS_RETURN_JAVA_GOLDEN')):
            fixture=root/(klass+'.json');golden=root/(klass+'.txt')
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/py),'--fixture-stock',str(stockWire),'--emit-path',str(fixture)],cwd=root,env=stockWireEnv,check=True,timeout=45)
            golden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.'+klass,str(fixture)],cwd=root,text=True,timeout=70))
            stockWireEnv[envkey]=str(golden)
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/py),'-v'],cwd=root,env=stockWireEnv,check=True,timeout=45)
        completeStock=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(WORLD/'economy'),'-p','test_capture_stock*.py','-v'],cwd=root,env=stockWireEnv,check=True,timeout=75,capture_output=True,text=True)
        stockCount=re.search(r'Ran (\d+) tests?',completeStock.stderr)
        check(stockCount is not None and int(stockCount.group(1))>=20 and 'skipped' not in completeStock.stderr and 'test_complete_earned_stock_pair_continuation_and_throw (test_capture_stock_signed_debit.SignedDebitTest.test_complete_earned_stock_pair_continuation_and_throw) ... ok' in completeStock.stderr,'full fresh capture paid-debit/custody SQLite suite not executed')
        captureStockTests=int(stockCount.group(1))
        workshopStageFixture=root/'stage33-workshop-paid-fixture.json';workshopStageGolden=root/'stage33-workshop-paid-golden.txt'
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_workshop_java.py'),'--emit-path',str(workshopStageFixture)],cwd=root,check=True,timeout=45)
        workshopStageGolden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.Stage33WorkshopPaidWireFixture',str(workshopStageFixture)],cwd=root,text=True,timeout=70))
        stageEnv={**os.environ,'ORIGINS_STAGE33_WORKSHOP_JAVA_GOLDEN':str(workshopStageGolden)}
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_workshop_java.py'),'-v'],cwd=root,env=stageEnv,check=True,timeout=45)
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_workshop_paid.py'),'-v'],cwd=root,check=True,timeout=45)
        wearFixture=root/'stage33-gather-continuity-fixture.json';wearGolden=root/'stage33-gather-continuity-golden.txt'
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_gather_continuity_java.py'),'--emit-path',str(wearFixture)],cwd=root,check=True,timeout=45)
        wearGolden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.Stage33GatherContinuityWireFixture',str(wearFixture)],cwd=root,text=True,timeout=70))
        check('PASS actual detached forced continuity file' in wearGolden.read_text(),'native gathering wearable same-file fixture missing')
        wearEnv={**os.environ,'ORIGINS_STAGE33_GATHER_CONTINUITY_JAVA_GOLDEN':str(wearGolden)}
        for file in ('test_stage33_gather_continuity_java.py','test_stage33_gather_continuity.py','test_stage33_gather_node_bridge.py'):
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/file),'-v'],cwd=root,env=wearEnv,check=True,timeout=45)



        cookFixture=root/'stage33-cook-paid-fixture.json';cookGolden=root/'stage33-cook-paid-golden.txt'
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_cook_java.py'),'--emit-path',str(cookFixture)],cwd=root,check=True,timeout=45)
        cookGolden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.Stage33CookPaidWireFixture',str(cookFixture)],cwd=root,text=True,timeout=70))
        check(cookGolden.read_text().count('STAGE33_COOK_GOLDEN ')==6,'six native exact Cook single-slot same-file proofs missing')
        cookEnv={**os.environ,'ORIGINS_STAGE33_COOK_JAVA_GOLDEN':str(cookGolden)}
        for file in ('test_stage33_cook_java.py','test_stage33_cook_paid.py'):
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/file),'-v'],cwd=root,env=cookEnv,check=True,timeout=45)
        cookSourceReopened=False
        if final_physical_packset is not None:
            from stage33_cook_paid import Book as CookBook
            cb=CookBook(final_physical_packset.read_bytes());check(len(cb.recipes)==6,'six exact current Cook recipe sources missing');cookSourceReopened=True

        alchemyFixture=root/'stage33-alchemy-paid-fixture.json';alchemyGolden=root/'stage33-alchemy-paid-golden.txt'
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_alchemy_java.py'),'--emit-path',str(alchemyFixture)],cwd=root,check=True,timeout=45)
        alchemyGolden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.Stage33AlchemyPaidWireFixture',str(alchemyFixture)],cwd=root,text=True,timeout=70))
        check(alchemyGolden.read_text().count('STAGE33_ALCHEMY_GOLDEN ')==4,'four native exact Alchemy reserve-preserving same-file proofs missing')
        alchemyEnv={**os.environ,'ORIGINS_STAGE33_ALCHEMY_JAVA_GOLDEN':str(alchemyGolden)}
        for file in ('test_stage33_alchemy_java.py','test_stage33_alchemy_paid.py'):
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/file),'-v'],cwd=root,env=alchemyEnv,check=True,timeout=45)
        alchemySourceReopened=False
        if final_physical_packset is not None:
            from stage33_alchemy_paid import Book as AlchemyBook
            ab=AlchemyBook(final_physical_packset.read_bytes());check(len(ab.recipes)==3,'three exact current Alchemy recipe sources missing');alchemySourceReopened=True

        foodFixture=root/'stage33-food-harvest-fixture.json';foodGolden=root/'stage33-food-harvest-golden.txt'
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_food_java.py'),'--emit-path',str(foodFixture)],cwd=root,check=True,timeout=45)
        foodGolden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.Stage33FoodHarvestWireFixture',str(foodFixture)],cwd=root,text=True,timeout=70))
        check(foodGolden.read_text().count('STAGE33_FOOD_GOLDEN ')==9,'nine native exact edible-bed same-file proofs missing')
        foodEnv={**os.environ,'ORIGINS_STAGE33_FOOD_JAVA_GOLDEN':str(foodGolden)}
        for file in ('test_stage33_food_java.py','test_stage33_food_nodes.py'):
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/file),'-v'],cwd=root,env=foodEnv,check=True,timeout=45)
        foodSourceReopened=False
        if final_physical_packset is not None:
            from stage33_food_nodes import Book as FoodBook
            fb=FoodBook(final_physical_packset.read_bytes());check(len(fb.sites)==9,'nine exact current edible sites missing');foodSourceReopened=True

        alchemyUseFixture=root/'stage33-alchemy-use-fixture.json';alchemyUseGolden=root/'stage33-alchemy-use-golden.txt'
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_alchemy_use_java.py'),'--emit-path',str(alchemyUseFixture)],cwd=root,check=True,timeout=45)
        alchemyUseGolden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.Stage33AlchemyUseWireFixture',str(alchemyUseFixture)],cwd=root,text=True,timeout=70))
        check(alchemyUseGolden.read_text().count('STAGE33_ALCHEMY_USE_GOLDEN ')==3 and alchemyUseGolden.read_text().count('STAGE33_CHALK_GOLDEN ')==1,'actual native Alchemy effects and private Chalk display proof missing')
        alchemyUseEnv={**os.environ,'ORIGINS_STAGE33_ALCHEMY_USE_JAVA_GOLDEN':str(alchemyUseGolden)}
        for file in ('test_stage33_alchemy_use_java.py','test_stage33_alchemy_use.py'):
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/file),'-v'],cwd=root,env=alchemyUseEnv,check=True,timeout=45)
        alchemyUseSourceReopened=False
        if final_physical_packset is not None:
            from stage33_alchemy_use import Book as AlchemyUseBook
            ab=AlchemyUseBook(final_physical_packset.read_bytes());check(len(ab.recipes)==3,'three exact current Alchemy field effect sources missing');alchemyUseSourceReopened=True

        fishingFixture=root/'stage33-fishing-fixture.json';fishingGolden=root/'stage33-fishing-golden.txt'
        subprocess.run([sys.executable,'-B',str(WORLD/'economy'/'test_stage33_fishing_java.py'),'--emit-path',str(fishingFixture)],cwd=root,check=True,timeout=45)
        fishingGolden.write_text(subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.Stage33FishingPaidWireFixture',str(fishingFixture)],cwd=root,text=True,timeout=70))
        check(fishingGolden.read_text().count('STAGE33_FISHING_GOLDEN ')==3,'actual native Fishing unchanged inventory and paid XP same-file proofs missing')
        fishingEnv={**os.environ,'ORIGINS_STAGE33_FISHING_JAVA_GOLDEN':str(fishingGolden)}
        for file in ('test_stage33_fishing_java.py','test_stage33_fishing_paid.py'):
            subprocess.run([sys.executable,'-B',str(WORLD/'economy'/file),'-v'],cwd=root,env=fishingEnv,check=True,timeout=45)

        survey=WORLD/'economy'/'capture_ball_regional_survey.json'
        terrainGuard=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureNurseryTerrainGuardTest',str(survey)],cwd=root,text=True,timeout=40)
        check('PASS 90 exact survey guard positions' in terrainGuard,'native nursery terrain guard failed')
        harvestObserver=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeCaptureNurseryHarvestObserverTest',str(layout)],cwd=root,text=True,timeout=40)
        check('PASS 15 strict candidate marker geometries' in harvestObserver,'native nursery hit observation failed')
        transform_src=HERE/'offline'
        transform_cases=(('CaptureNurseryTransformCheck','origins.capture-nursery.offline-test.mixins.json','PASS actual Mixin 0.8.7 transform of direct vanilla break'),
                         ('CaptureStockProductionTransformCheck','origins.capture-stock-production.offline-test.mixins.json','PASS actual Mixin 0.8.7 transform three exact ordinary output paths'),
                         ('CaptureNurseryTerrainTransformCheck','origins.capture-nursery-terrain.offline-test.mixins.json','PASS actual Mixin 0.8.7 native explosion/piston/world-set/world-break terrain hooks'))
        for klass,config,expected in transform_cases:
            transform_out=root/klass;transform_out.mkdir()
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',native_cp(out,runtime,attachment,loader),'-d',str(transform_out),str(transform_src/(klass+'.java'))],cwd=root,check=True,timeout=45)
            (transform_out/config).write_bytes((transform_src/config).read_bytes())
            tr=subprocess.check_output([java,'-Xmx350m','-XX:+UseSerialGC','-cp',native_cp(transform_out,out,runtime,attachment,loader),klass],cwd=root,text=True,timeout=70)
            check(expected in tr,'missing exact nursery native transform '+klass)
        finalDisplay=False
        finalHitWire=False
        if final_physical_packset is not None and stormfern_marker_candidate is not None:
            from final_gather_node_coordinator import Book as FinalNodeBook
            from final_gather_hit_wire import decode as final_hit_decode
            fb=FinalNodeBook(final_physical_packset.read_bytes(),stormfern_marker_candidate.read_bytes());fh=root/'final-frost-hit.json';sh=root/'final-stormfern-hit.json';hitout=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FinalGatherHitWireTest',str(fh),str(sh)],cwd=root,text=True,timeout=40);fhit=final_hit_decode(fh.read_bytes(),fb);shit=final_hit_decode(sh.read_bytes(),fb);check('PASS detached final six/native Stormfern alias hit envelopes' in hitout and (fhit.alias,fhit.pool,fhit.origin)==('kettle','kettle',1) and (shit.alias,shit.pool,shit.origin,shit.leave_count)==('windfold_bank','stormfern_bank',2,7),'native-to-Python final hit wire mismatch');finalHitWire=True
            from final_gather_node_coordinator import Coordinator as FinalNodeCoordinator,canon as final_canon
            from test_final_gather_node_coordinator import Host as DisplayFixture, u as display_uuid
            dh=DisplayFixture(fb);db=FinalNodeCoordinator(root/'display-fixture.db',display_uuid(90),fb,create=True)
            try:
                db.enroll(dh,display_uuid(1));db.submit(dh,display_uuid(1),dh.hit(display_uuid(1),'windfold_bank',100,50,7));frame=root/'final-display.json';frame.write_bytes(final_canon(db.display_frame(108)))
            finally:db.close()
            displayed=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FinalGatherDisplayFrameTest',str(frame)],cwd=root,text=True,timeout=40);check('PASS final nine-pool native display frame exact' in displayed,'final native marker display wire mismatch');finalDisplay=True
        finalXpWire=False
        if final_physical_packset is not None:
            from final_gather_profession_progress import Book as GatherXpBook,Progress as GatherXpProgress,PaidGather,Wear as GatherWear,GEOMETRY as FINAL_GEOMETRY,plan as gather_xp_plan
            from final_gather_xp_wire import encode as xp_wire_encode,decode_ack as xp_wire_ack
            from uuid import UUID
            gb=GatherXpBook(final_physical_packset.read_bytes());u=lambda i:str(UUID(int=i));gp=GatherXpProgress(u(1),u(2),FINAL_GEOMETRY,0,None,(0,719,0));gw0=GatherWear('owrh_uses2',u(1),u(2),u(5),'d'*64,'e'*64,3);gw1=GatherWear('owrh_uses2',u(1),u(2),u(5),'d'*64,'e'*64,0);paid=PaidGather(u(4),u(1),u(2),u(3),FINAL_GEOMETRY,'stormfern_fiber',3,100,0,600,3,0,0,1,u(5),'d'*64,'a'*64,'b'*64,gb.source['stormfern_fiber'][3],True,True,True,(gw0,),(gw1,));gm=gather_xp_plan(gb,paid,gp);gw=root/'gather-xp-wire.json';ga=root/'gather-xp-ack.json';gw.write_bytes(xp_wire_encode(gm));crossXp=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FinalGatherXpWireTest',str(gw),str(ga)],cwd=root,text=True,timeout=40);check('PASS exact Python final gather XP wire' in crossXp and xp_wire_ack(ga.read_bytes(),gm)=='f'*64,'cross-language final XP marker wire mismatch');finalXpWire=True
        finalGatherPipe=False
        if finalHitWire and finalXpWire:
            from final_gather_local_ipc import PrivateFinalGatherPipe
            for lane in ('hit','xp'):
                proc=subprocess.Popen([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FinalGatherLocalIpcTest',lane],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE);channel=PrivateFinalGatherPipe(proc,proc.pid)
                try:
                    answer=channel.receive_accepted_hit(fb) if lane=='hit' else channel.exchange_started(gm);proc.wait(timeout=7);diagnostic=proc.stderr.read().decode();check((answer.alias=='windfold_bank' and answer.pool=='stormfern_bank' if lane=='hit' else answer=='f'*64) and proc.returncode==0 and 'PASS detached final gather inherited HMAC pipe' in diagnostic,'final native gather inherited pipe mismatch')
                finally:
                    if proc.poll() is None:proc.kill();proc.wait()
                    proc.stderr.close();channel.close()
            finalGatherPipe=True
        stormfernNative=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeStormfernProjectionTest'],cwd=root,text=True,timeout=70)
        check('PASS six native Stormfern aliases/three shared pools x3 grades' in stormfernNative and {int(q):d for q,d in re.findall(r'stormfern,([123]),([0-9a-f]{64})',stormfernNative)}=={q:material_digest('stormfern_fiber',q) for q in (1,2,3)},'native Stormfern projection/commodity mismatch')
        gatherCallback=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeGatherCallbackTest'],cwd=root,text=True,timeout=40)
        check('PASS: native six-site marker/event/source contract, closed observer' in gatherCallback,'native gather callback contract failed')
        gatherProjection=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeGatherProjectionTest'],cwd=root,text=True,timeout=70)
        check('PASS: all six native gather sites x3 grades, first empty/stack output, closed writer' in gatherProjection,'native gather projection failed')
        gatherSave=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',native_cp(out,runtime,attachment),'origins.workshop.NativeGatherFabricReceiptTest'],cwd=root,text=True,timeout=70)
        check('PASS: native current gathering output + wear marker same-file, absent/foreign stage refusal, closed host' in gatherSave,'native gather same-file fixture failed')
        fieldComposite=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FieldUseCoordinatorTest'],cwd=root,text=True,timeout=40)
        check('PASS: exact field STARTED lease/marker coordinator, no registration' in fieldComposite,'native field composite failed')
        wireVerified=False;pipeVerified=False;coordinatorVerified=False;currentStageVerified=False;fieldWireVerified=False
        if review is not None:
            from workshop_native_cas import Book,read,REVIEW,plan
            from workshop_native_wire import encode_plan,decode_proof
            from test_workshop_native_cas import cell,request,snapshot,eligibility,Z
            from dataclasses import replace
            peer=read(review.read_bytes(),REVIEW);book=Book(raw,peer['REVIEW_ONLY/ORIGINS-Canonical-Workshops-OFF.zip'])
            cells=[None]*41;cells[5]=cell(book,'stormfern_wrap',2,1);cells[0]=cell(book,'stormfern_fiber',3,2)
            s=snapshot(cells,replace(Z,practice=(3,)*9));r=request('reedlock_poultice',2);p=plan(book,r,s,eligibility(book,r,s))
            wire=root/'plan.tsv';proof=root/'proof.tsv';wire.write_bytes(encode_plan(p))
            cross=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopWireTest',str(wire),str(proof)],cwd=root,text=True,timeout=40)
            check('PASS: exact Python Workshop wire, native snapshot/XP/debit recomputation and malformed refusal' in cross and decode_proof(proof.read_bytes(),p).after==p.after,'private wire fixture mismatch')
            wireVerified=True
            composite=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopCoordinatorTest',str(wire)],cwd=root,text=True,timeout=40)
            check('PASS: exact STARTED lease/tick/wire coordinator policy; closed host' in composite,'closed native coordinator policy failed')
            coordinatorVerified=True
            if physical_geometry is not None:
                currentBook=Book(raw,peer['REVIEW_ONLY/ORIGINS-Canonical-Workshops-OFF.zip'],physical_geometry=physical_geometry.read_bytes())
                currentPlan=plan(currentBook,r,s,eligibility(currentBook,r,s));currentWire=root/'current.tsv';currentProof=root/'current-proof.tsv';currentWire.write_bytes(encode_plan(currentPlan))
                resultCurrent=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopWireTest',str(currentWire),str(currentProof)],cwd=root,text=True,timeout=40)
                check('PASS: exact Python Workshop wire' in resultCurrent and decode_proof(currentProof.read_bytes(),currentPlan).after==currentPlan.after,'current stage native wire/proof failed')
                currentComposite=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopCoordinatorTest',str(currentWire)],cwd=root,text=True,timeout=40)
                check('PASS: exact STARTED lease/tick/wire coordinator policy' in currentComposite,'current stage native composite failed')
                currentStageVerified=True
                from field_use_native_cas import Book as FieldBook,plan as field_plan
                from field_use_native_wire import encode as field_encode,decode as field_decode
                from field_use_local_ipc import PrivateFieldPipe
                from test_field_use_native_cas import FieldUse
                fixture=FieldUse();fixture.book=FieldBook(currentBook,peer['REVIEW_ONLY/ORIGINS-Canonical-Workshops-OFF.zip'])
                request,st,elig=fixture.fixture('cistern_fitting',3,0);fieldPlan=field_plan(fixture.book,request,st,elig)
                fw=root/'field-plan.json';fp=root/'field-proof.json';fw.write_bytes(field_encode(fieldPlan))
                wireField=subprocess.check_output([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FieldUseWireTest',str(fw),str(fp)],cwd=root,text=True,timeout=40)
                check('PASS: exact current field Python-native canonical plan' in wireField and field_decode(fp.read_bytes(),fieldPlan).after==fieldPlan.after,'field native wire refused')
                proc=subprocess.Popen([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.FieldUseLocalIpcTest'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE);channel=PrivateFieldPipe(proc,proc.pid)
                try:
                    receipt=channel.exchange_once(fieldPlan);proc.wait(timeout=7);output=proc.stderr.read().decode()
                    check(receipt.after==fieldPlan.after and proc.returncode==0 and 'PASS: current field native inherited private HMAC pipe once' in output,'field private pipe fixture refused')
                    fieldWireVerified=True
                finally:
                    if proc.poll() is None:proc.kill();proc.wait()
                    proc.stderr.close();channel.close()

            from workshop_local_ipc import PrivateWorkshopPipe
            proc=subprocess.Popen([java,'-Xmx180m','-cp',native_cp(out,runtime,attachment),'origins.workshop.WorkshopLocalIpcTest'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            channel=PrivateWorkshopPipe(proc,proc.pid)
            try:
                receipt=channel.exchange_once(p);proc.wait(timeout=7);output=proc.stderr.read().decode()
                check(receipt.after==p.after and proc.returncode==0 and 'PASS: native Workshop dedicated inherited pipe once' in output,'native inherited private pipe fixture refused: '+output)
                pipeVerified=True
            finally:
                if proc.poll() is None:proc.kill();proc.wait()
                proc.stderr.close();channel.close()
        check(compiled_source=={p.name:sha(p) for p in (*sorted(HERE.glob('*.java')),*sorted((HERE/'mixin').glob('*.java')))} and verifier_sha==sha(Path(__file__).resolve()) and python_source=={p.name:sha(p) for p in sorted((WORLD/'economy').glob('*.py'))},'source changed during native compile/test; refuse report')
        return dict(schema='origins/workshop-native-projection/1',pinnedInputs=PINS,referenceSha256=sha(runtime),source=compiled_source,verifierSha256=verifier_sha,pythonSource=python_source,nativeOutputs=15,nativeCommercialGrades=3,trainingExcluded=True,detachedProjection=True,refusesChangedInventory=True,refusesReorderedDebits=True,refusesFullInventory=True,hostRegistered=False,nativeSameFileSave=False,detachedFabricSameFileFixture=True,nativeProgressDigestMatches=True,nativeAdmissionContract=True,detachedWireFixture=wireVerified,detachedInheritedPipe=pipeVerified,nativeCompositeContract=coordinatorVerified,currentPhysicalStageWire=currentStageVerified,nativeFieldUseDetached=True,nativeGatherCommodityDigests=6,detachedNativeFieldSameFile=True,closedFieldAdmission=True,closedFieldComposite=True,detachedFieldWireAndPipe=fieldWireVerified,closedFinal33Scope=True,detachedNativeStarterServiceReceipt=True,detachedNativeCaptureStockIdentity=True,detachedNativeCaptureProjection=True,detachedNativeCaptureStockReceipt=True,detachedNativeCaptureHarvest=True,detachedNurseryPalette=True,closedNativeNurseryShape=True,closedNativeNurseryPlacement=True,closedNativeNurseryProtection=True,closedNativeNurseryTerrainGuard=True,closedNativeNurseryHarvestObserver=True,nurseryProtectionTransformsOffline=True,detachedNativeCaptureStockWireGolden=True,detachedNativeCaptureBarter=True,detachedNativeCaptureV2Heads=True,detachedNativeCaptureThrowCorrelation=True,detachedNativeCaptureMissReturn=True,syntheticStockV9IndependentDebitSQLite=True,captureStockTests=captureStockTests,detachedNativeStage33WorkshopPaid=True,syntheticStage33WorkshopProgressSQLite=True,stage33WorkshopExactArchiveReopened=False,detachedNativeStage33FishingPaidThreeReceipts=True,syntheticStage33FishingPaidSQLite=True,detachedNativeStage33AlchemyUseThreeEffects=True,detachedNativePrivateChalkDisplay=True,syntheticStage33AlchemyUseSQLite=True,stage33AlchemyUseExactSourceReopened=alchemyUseSourceReopened,detachedNativeStage33FoodHarvestNineSites=True,syntheticStage33FoodHitSQLite=True,stage33FoodExactSourceReopened=foodSourceReopened,detachedNativeStage33AlchemyPaidFourExchanges=True,syntheticStage33AlchemyPaidSQLite=True,stage33AlchemyExactSourceReopened=alchemySourceReopened,detachedNativeStage33CookPaidSixRecipes=True,syntheticStage33CookPaidSQLite=True,stage33CookExactSourceReopened=cookSourceReopened,detachedNativeStage33GatherContinuity=True,syntheticStage33GatherWearSQLite=True,syntheticStage33GatherNodeSharedJoinSQLite=True,stage33GatherExactArchiveReopened=False,captureLiveCobblemonRegistry=False,closedFinalGatherObserver=True,closedStormfernAliasProjection=True,closedGatherXpSameFileProjection=True,detachedFinalGatherXpWire=finalXpWire,detachedFinalGatherHitWire=finalHitWire,detachedFinalGatherHmacPipe=finalGatherPipe,detachedFinalGatherDisplayFrame=finalDisplay,closedNativeGatherCallback=True,detachedNativeGatherProjection=True,detachedNativeGatherSameFile=True,liveFieldWearAuthority=False,privateTransportMounted=False,installedFreeze=False,realClientObserved=False,liveInventoryMutation=False,startedMinecraftServer=False)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('--java',default='java');p.add_argument('--review',type=Path);p.add_argument('--physical-geometry',type=Path);p.add_argument('--final-physical-packset',type=Path);p.add_argument('--stormfern-marker-candidate',type=Path);a=p.parse_args()
    print(json.dumps(verify(a.inputs,a.java,a.review,a.physical_geometry,a.final_physical_packset,a.stormfern_marker_candidate),sort_keys=True))
