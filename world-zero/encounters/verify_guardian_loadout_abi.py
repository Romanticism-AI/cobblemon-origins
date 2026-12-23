"""Compile the unregistered Guardian read-only checker; runs no Minecraft code."""
from argparse import ArgumentParser
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from guardian_loadouts import compile_loadouts, java_table
from build_guardian_multi_review_library import build as build_candidate_library
from build_guardian_solo_review_library import build as build_solo_candidate_library

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'fishing/native/settlement'))
from compile_rebuilt_reference import KOTLIN, PINS, REMAPPER, sha


def verify_native_choice_abi(jar,java):
    # Exact pinned Cobblemon dispatch chain. Choice callbacks inside
    # BattleActor.turn precede publishing PokemonBattle.turn's field.
    classes={
        'com.cobblemon.mod.common.api.battles.model.actor.AIBattleActor':(
            '24: invokevirtual','ShowdownActionRequest.iterate','27: invokevirtual','setActionResponses',
            '21: invokeinterface','BattleAI.choose'),
        'com.cobblemon.mod.common.api.battles.model.actor.BattleActor':(
            '108: putfield','mustChoose:Z','122: invokevirtual','sendUpdate',
            '237: invokevirtual','ShowdownActionResponse.isValid','371: putfield','378: invokevirtual','checkForInputDispatch'),
        'com.cobblemon.mod.common.api.battles.model.PokemonBattle':(
            '46: invokevirtual','BattleActor.turn:()V','497: putfield','turn:I'),
        'com.cobblemon.mod.common.battles.interpreter.instructions.TurnInstruction':(
            '50: invokevirtual','PokemonBattle.turn:(I)V'),
    }
    for clazz,tokens in classes.items():
        bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(jar),clazz],text=True,timeout=20)
        for token in tokens:
            if token not in bytecode:raise ValueError('Native choice ABI changed: '+clazz+' '+token)
    # Verify exact bytecode instructions, not just unassociated token
    # occurrences, and the order of the normal callback vs turn publish.
    actor=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(jar),
        'com.cobblemon.mod.common.api.battles.model.actor.BattleActor'],text=True,timeout=20)
    battle=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(jar),
        'com.cobblemon.mod.common.api.battles.model.PokemonBattle'],text=True,timeout=20)
    ai=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(jar),
        'com.cobblemon.mod.common.api.battles.model.actor.AIBattleActor'],text=True,timeout=20)
    turn=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(jar),
        'com.cobblemon.mod.common.battles.interpreter.instructions.TurnInstruction'],text=True,timeout=20)
    for source,bci,name in (
        (actor,122,'sendUpdate'),(actor,108,'mustChoose'),(actor,237,'ShowdownActionResponse.isValid'),
        (actor,371,'mustChoose'),(actor,378,'checkForInputDispatch'),
        (battle,46,'BattleActor.turn:()V'),(battle,497,'turn:I'),
        (ai,24,'ShowdownActionRequest.iterate'),(ai,27,'setActionResponses'),
        (ai,21,'BattleAI.choose'),(turn,50,'PokemonBattle.turn:(I)V')):
        if not any(line.strip().startswith(str(bci)+':') and name in line for line in source.splitlines()):
            raise ValueError('Wrong exact native choice call site: '+str(bci)+' '+name)

def verify_native_multi_abi(jar,java):
    with ZipFile(jar) as z:
        bundled=z.read('data/cobblemon/showdown.zip')
    if sha(bundled)!='19fd277e25b32f23d58c00341e8608c77929ba989a273fb82f9815b2153036d1':
        raise ValueError('Changed bundled Showdown ABI')
    with ZipFile(BytesIO(bundled)) as z:
        for name,digest,tokens in (
            ('sim/dex-formats.js','b37996194171f19bb184e41c6fea55d70de897a40fa27d6630cfbbf1a1647247',
             ('this.gameType === "multi" || this.gameType === "freeforall" ? 4 : 2',)),
            ('sim/battle.js','42ebb13156782e1f4932ad198c2a2da4749d3e9e3f78c80e63cd15703881fc88',
             ('this.sides = Array(format.playerCount).fill(null);','Missing sides:',
              'if (this.sides.every((playerSide) => !!playerSide) && !this.started)'))):
            data=z.read(name)
            if sha(data)!=digest or any(token not in data.decode() for token in tokens):
                raise ValueError('Changed symmetric format '+name)
    view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
        '-classpath',str(jar),'com.cobblemon.mod.common.battles.interpreter.instructions.DamageInstruction'],
        text=True,timeout=20)
    for token in ('getMostRecentCauser','postActionEffect$lambda$0$1',
                  'Pokemon.setCurrentHealth:(I)V'):
        if token not in view:raise ValueError('Changed native damage boundary '+token)
    healing=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
        '-classpath',str(jar),'com.cobblemon.mod.common.battles.interpreter.instructions.HealInstruction'],
        text=True,timeout=20)
    for token in ('invoke$lambda$2','722: invokevirtual','Pokemon.setCurrentHealth:(I)V'):
        if token not in healing:raise ValueError('Changed native heal boundary '+token)

    for name,tokens in {
        'MoveInstruction':('String spread','BattleMessage.optionalArgument','getSpreadTargets','getTargetPokemon'),
        'WinInstruction':('String &','UUID','getActor'),
    }.items():
        view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(jar),'com.cobblemon.mod.common.battles.interpreter.instructions.'+name],
            text=True,timeout=20)
        if any(token not in view for token in tokens):raise ValueError('Changed native engine instruction '+name)

def verify_native_scenario_clone_abi(jar,java):
    # Exact supported stock battle-copy path and actual team serialization.
    # No registry startup, clone allocation or saved Pokémon mutation here.
    prefix='com.cobblemon.mod.common.'
    expected={
        'battles.pokemon.BattlePokemon$Companion':[(38,'Pokemon.clone$default'),(45,'isBattleClone'),(55,'uncatchable'),(67,'aload_2')],
        'pokemon.Pokemon':[(63,'Codec.encodeStart'),(87,'Codec.decode'),(123,'UUID.randomUUID'),(22,'iconst_1')],
        'battles.pokemon.BattlePokemon':[(1,'effectedPokemon'),(4,'Pokemon.getMoveSet')],
        'api.storage.party.PartyStore':[(95,'safeCopyOf'),(142,'playerOwned')],
        'battles.BattleRegistry':[(46,'getEffectedPokemon'),(288,'Pokemon.getMoveSet'),(490,'packTeam')],
        'battles.actor.PlayerBattleActor':[(52,'getEffectedPokemon'),(56,'getOriginalPokemon'),(59,'Intrinsics.areEqual'),(62,'ifeq')],
        'api.moves.MoveTemplate':[(3,'create:(II)')],
    }
    for clazz,sites in expected.items():
        raw=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(jar),prefix+clazz],text=True,timeout=20)
        for bci,token in sites:
            if not any(line.strip().startswith(str(bci)+':') and token in line for line in raw.splitlines()):
                raise ValueError('Changed stock clone/pack/XP ABI '+clazz+' '+str(bci)+' '+token)
    print('PASS exact stock safeCopyOf, new UUID, effected MoveSet, native packTeam and no-clone-XP call sites')

def verify_native_online_abi(remapped,java):
    # Pin the dedicated online-mode login path and non-local open channel
    # read methods; test bytecode only, no client or auth request.
    classes={
        'net.minecraft.class_3806':('String online-mode','field_16813:Z'),
        'net.minecraft.class_3176':('class_3806.field_16813:Z','method_3864:(Z)V'),
        'net.minecraft.server.MinecraftServer':('boolean method_3828()','Field field_4543:Z','void method_3864(boolean)','boolean method_3724()','method_27050'),
        'net.minecraft.class_5218':('String .','field_24188:'),
        'net.minecraft.class_2535':('boolean method_10758()','Channel.isOpen:()Z','boolean method_10756()','LocalChannel','LocalServerChannel'),
        'net.minecraft.class_3248':('MinecraftServer.method_3828:()Z','class_2535.method_10756:()Z'),
        'net.minecraft.class_3248$1':('MinecraftSessionService.hasJoinedServer','MinecraftServer.method_3724:()Z','multiplayer.disconnect.unverified_username','multiplayer.disconnect.authservers_down'),
    }
    for clazz,tokens in classes.items():
        view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(remapped),clazz],text=True,timeout=20)
        for token in tokens:
            if token not in view:raise ValueError('Native online ABI changed '+clazz+' '+token)
    print('PASS pinned dedicated online-mode, actual session service and local/auth fallback refusal ABI')

def verify(catalog, artifacts, java,candidate_out=None,candidate_proof_out=None,engine_study_out=None,solo_candidate_out=None,solo_proof_out=None):
    files={k:artifacts/(k+'.jar') for k in ('mojang','loader','intermediary','cobblemon')}
    for k,p in files.items():
        if sha(p.read_bytes())!=PINS[k]:
            raise ValueError('Wrong exact offline input: '+k)
    report=compile_loadouts(catalog,files['cobblemon'],ROOT/'encounters/milestones.json')
    verify_native_choice_abi(files['cobblemon'],java)
    verify_native_multi_abi(files['cobblemon'],java)
    verify_native_scenario_clone_abi(files['cobblemon'],java)
    with TemporaryDirectory(prefix='origins-guardian-loadout-abi-') as tmp:
        w=Path(tmp);libs=w/'libs';libs.mkdir()
        subprocess.run([sys.executable,str(ROOT/'encounters/simulate_guardian_multi.py'),
            '--catalog',str(catalog),'--jar',str(files['cobblemon']),'--seeds','16',
            '--out',str(engine_study_out or w/'Guardian-Multi-Engine-Study.json')],check=True,timeout=180)
        with ZipFile(files['loader']) as z:
            common=json.loads(z.read('fabric-installer.json'))['libraries']['common']
        for cfg in common:
            _,name,version=cfg['name'].split(':')
            filename=f'{name}-{version}.jar'
            blob=(artifacts/'loader-libs'/filename).read_bytes()
            if sha(blob)!=cfg['sha256']:
                raise ValueError('Wrong remap dependency: '+filename)
            (libs/filename).write_bytes(blob)
        with ZipFile(files['mojang']) as z:
            (w/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for entry in z.namelist():
                if entry.startswith('META-INF/libraries/') and entry.endswith('.jar'):
                    dst=libs/Path(entry).name
                    if dst.exists():
                        raise ValueError('Ambiguous bundled remap dependency')
                    dst.write_bytes(z.read(entry))
        with ZipFile(files['cobblemon']) as z:
            with ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as k:
                std=k.read('META-INF/jars/kotlin-stdlib-2.2.20.jar')
        if sha(std)!=KOTLIN:
            raise ValueError('Wrong nested exact Kotlin dependency')
        (w/'kotlin.jar').write_bytes(std)
        (w/'RemapOnly.java').write_text(REMAPPER)
        cp=os.pathsep.join(map(str,(files['loader'],files['intermediary'],*sorted(libs.glob('*.jar')))))
        subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp,'RemapOnly.java'],
                       cwd=w,check=True,timeout=90)
        remapped=w/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        verify_native_online_abi(remapped,java)
        cp=os.pathsep.join(map(str,(remapped,w/'kotlin.jar',files['cobblemon'],files['loader'],*sorted(libs.glob('*.jar')))))
        table=w/'GuardianLoadoutSpec.java';table.write_text(java_table(report))
        native=ROOT/'wildlife/native'
        out=w/'classes';out.mkdir()
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
                        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(out),
                        str(table),str(native/'GuardianLoadoutObservation.java'),
                        str(native/'GuardianLoadoutObservationTest.java'),
                        str(native/'GuardianEvidence.java'),str(native/'GuardianEvidenceTest.java'),str(native/'GuardianNativeObservableTest.java'),str(native/'ReceiptAuthority.java'),
                        str(native/'GuardianProposalStartGate.java'),
                        str(native/'GuardianProposalStartGateTest.java'),str(native/'GuardianTactics.java'),
                        str(native/'GuardianTacticsTest.java'),str(native/'GuardianChoiceAI.java'),
                        str(native/'GuardianChoiceAITest.java'),str(native/'GuardianMultiEvidence.java'),
                        str(native/'GuardianMultiEvidenceTest.java'),str(native/'GuardianMultiHpBoundary.java'),
                        str(native/'GuardianMultiHpBoundaryTest.java'),str(native/'GuardianMultiHpTransformCheck.java'),
                        str(native/'GuardianMultiRoster.java'),str(native/'GuardianMultiRosterTest.java'),
                        str(native/'GuardianMultiReviewReceipt.java'),str(native/'GuardianMultiReviewReceiptTest.java'),
                        str(native/'GuardianMultiSeatAuthority.java'),str(native/'GuardianMultiSeatAuthorityTest.java'),
                        str(native/'GuardianMultiArena.java'),str(native/'GuardianMultiArenaTest.java'),
                        str(native/'GuardianMultiFullMapArenaTest.java'),
                        str(native/'GuardianReedglassOptionalPairObservation.java'),str(native/'GuardianReedglassOptionalPairObservationTest.java'),
                        str(native/'GuardianReedglassSoloRoster.java'),str(native/'GuardianReedglassSoloDispatch.java'),str(native/'GuardianReedglassSoloRosterTest.java'),
                        str(native/'GuardianReedglassLimitedScenarioDispatch.java'),str(native/'GuardianReedglassLimitedScenarioDispatchTest.java'),
                        str(native/'GuardianReedglassSoloSeatAuthority.java'),str(native/'GuardianReedglassSoloSeatAuthorityTest.java'),
                        str(native/'GuardianSoloDamageEvidence.java'),str(native/'GuardianSoloDamageEvidenceTest.java'),
                        str(native/'GuardianReedglassLateScopeTest.java'),
                        str(native/'GuardianMagikarpScenarioAffordance.java'),str(native/'GuardianMagikarpScenarioAffordanceTest.java'),
                        str(native/'GuardianLimitedRootScenarioAffordance.java'),str(native/'GuardianLimitedRootScenarioAffordanceTest.java'),
                        str(native/'Stage33LimitedRootScenarioReview.java'),str(native/'Stage33LimitedRootScenarioReviewTest.java'),
                        str(native/'GuardianLimitedScenarioPairRoster.java'),str(native/'GuardianLimitedScenarioPairRosterTest.java'),
                        str(native/'GuardianLimitedScenarioPairDispatch.java'),str(native/'GuardianLimitedScenarioPairDispatchTest.java'),
                        str(native/'GuardianMultiSession.java'),str(native/'GuardianMultiSessionTest.java'),
                        str(native/'GuardianMultiSignedDraft.java'),str(native/'GuardianMultiSignedDraftTest.java'),
                        str(native/'GuardianMultiChoiceAI.java'),str(native/'GuardianMultiChoiceAITest.java'),
                        str(native/'GuardianMultiNativeBridge.java'),str(native/'GuardianMultiNativeBridgeTest.java'),
                        str(native/'GuardianMultiReviewSpool.java'),str(native/'GuardianMultiReviewSpoolTest.java'),
                        str(native/'Stage33NativeEventSpool.java'),str(native/'Stage33NativeEventSpoolTest.java'),
                        str(native/'Stage33SoloGuardianEventExporter.java'),str(native/'Stage33SoloGuardianEventExporterTest.java'),
                        str(native/'GuardianStage33PairGeometryTest.java'),str(native/'Stage33PairGuardianEventExporter.java'),str(native/'Stage33PairGuardianEventExporterTest.java'),
                        str(native/'Stage33ReturnPathWitness.java'),str(native/'Stage33ReturnEventExporter.java'),str(native/'Stage33ReturnEventExporterTest.java'),
                        str(native/'Stage33EggContactWitness.java'),str(native/'Stage33EggEventExporter.java'),str(native/'Stage33EggEventExporterTest.java'),
                        str(native/'Stage33SurveyProgressWitness.java'),str(native/'Stage33SurveyProgressWitnessTest.java'),
                        str(native/'renewable_population/Full43NativeRoster.java'),str(native/'renewable_population/Woodland43NativeRoster.java'),
                        str(native/'GuardianReedglassCurrentPairReview.java'),str(native/'GuardianReedglassCurrentPairReviewTest.java'),
                        str(native/'GuardianStage33LowerRealmPairReview.java'),str(native/'GuardianStage33LowerRealmPairReviewTest.java'),
                        str(native/'GuardianStage33BalanceDraft.java'),str(native/'GuardianStage33BalanceDraftTest.java'),
                        str(native/'GuardianStage33FixedDamageDraft.java'),str(native/'GuardianStage33FixedDamageDraftTest.java'),
                        str(native/'GuardianMultiPrivateHost.java'),str(native/'GuardianMultiPrivateHostTest.java'),
                        str(native/'GuardianMultiApprovalProvider.java'),str(native/'GuardianMultiApprovalProviderTest.java'),
                        str(native/'GuardianMultiInstalledWorldTrust.java'),str(native/'GuardianMultiInstalledWorldTrustTest.java'),
                        str(native/'GuardianMultiLateInstalledWorldTrust.java'),str(native/'GuardianMultiLateInstalledWorldTrustTest.java'),
                        *map(str,sorted(native.glob('GuardianMulti*Mixin.java')))],check=True,timeout=45)
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianLoadoutObservationTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianProposalStartGateTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianTacticsTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianChoiceAITest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiEvidenceTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiHpBoundaryTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiRosterTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiReviewReceiptTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiSeatAuthorityTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiArenaTest',str(ROOT/'encounters/native_pair/guardian_multi_arenas.json')],
            text=True,timeout=10)
        print(result.strip())
        subprocess.run([sys.executable,str(ROOT/'encounters/native_pair/test_guardian_multi_arena.py')],check=True,timeout=10)
        reedglass=ROOT/'encounters/native_pair'
        optional_map=os.environ.get('ORIGINS_REEDGLASS_OPTIONAL_MAP')
        reed_args=[str(reedglass/'reedglass-optional-pair-02c.json')]
        if optional_map:reed_args.append(optional_map)
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianReedglassOptionalPairObservationTest',*reed_args],text=True,timeout=10)
        print(result.strip())
        subprocess.run([sys.executable,str(reedglass/'test_reedglass_optional_pair.py')],check=True,timeout=20,
            env=dict(os.environ,ORIGINS_CANONICAL_CATALOG=str(catalog),ORIGINS_COBBLEMON_JAR=str(files['cobblemon'])))
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianReedglassSoloRosterTest',str(reedglass/'reedglass-canonical-solo-02c.json')],text=True,timeout=15)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianReedglassLimitedScenarioDispatchTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianReedglassSoloSeatAuthorityTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianSoloDamageEvidenceTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianEvidenceTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianNativeObservableTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMagikarpScenarioAffordanceTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianLimitedRootScenarioAffordanceTest',str(reedglass/'limited-root-scenario-allowlist.json')],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianLimitedScenarioPairRosterTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianLimitedScenarioPairDispatchTest'],text=True,timeout=10)
        print(result.strip())
        subprocess.run([sys.executable,str(ROOT/'encounters/test_audit_root_native_scenario_access.py')],check=True,timeout=40,
            env=dict(os.environ,ORIGINS_CANONICAL_CATALOG=str(catalog),ORIGINS_COBBLEMON_JAR=str(files['cobblemon'])))
        if optional_map:
            subprocess.run([sys.executable,str(reedglass/'simulate_root_scenario_multi.py'),'--archive',optional_map,
                '--catalog',str(catalog),'--jar',str(files['cobblemon']),'--limited','--out',str(w/'All90-Limited-Scenario-Multi-Study.json')],check=True,timeout=180)
            subprocess.run([sys.executable,str(reedglass/'simulate_magikarp_scenario_affordance.py'),'--archive',optional_map,
                '--catalog',str(catalog),'--jar',str(files['cobblemon']),'--out',str(w/'F003-Ephemeral-Engine-Study.json')],check=True,timeout=120)
            solo=w/'Reedglass-Solo-Geometry-Check.json'
            subprocess.run([sys.executable,str(reedglass/'build_reedglass_solo_scope.py'),'--archive',optional_map,
                '--catalog',str(catalog),'--jar',str(files['cobblemon']),'--out',str(solo)],check=True,timeout=20)
            if solo.read_bytes()!=(reedglass/'reedglass-canonical-solo-02c.json').read_bytes():
                raise ValueError('Changed separate canonical Reedglass solo geometry')


        source=ROOT/'encounters/native_pair'
        full_args=[str(source/'guardian_multi_arenas.json'),
            str(source/'guardian_multi_arenas-full-v1.json'),str(source/'guardian_multi_arenas-full-v3.json'),
            str(source/'guardian_multi_arenas-full-v3-physical.json'),str(source/'guardian_multi_arenas-full-v3-physical-starters.json'),
            str(source/'guardian_multi_arenas-full-v3-physical-commercial.json')]
        raw_maps=[os.getenv(k) for k in ('ORIGINS_SYMMETRIC_FULL_V1','ORIGINS_SYMMETRIC_FULL_V3','ORIGINS_SYMMETRIC_FULL_V3_PHYSICAL',
                      'ORIGINS_SYMMETRIC_FULL_V3_STARTERS','ORIGINS_SYMMETRIC_FULL_31DB')]
        if all(raw_maps):full_args+=raw_maps
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiFullMapArenaTest',*full_args],text=True,timeout=25)
        print(result.strip())
        subprocess.run([sys.executable,str(source/'test_guardian_multi_full_map.py')],check=True,timeout=10)
        subprocess.run([sys.executable,str(source/'test_guardian_world_installation.py')],check=True,timeout=90)
        subprocess.run([sys.executable,str(source/'test_31db_existing_scenario_witnesses.py')],check=True,timeout=20)
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianReedglassLateScopeTest',str(source/'reedglass-canonical-solo-02c.json'),str(source/'reedglass-canonical-solo-31db.json'),
            str(source/'reedglass-optional-pair-02c.json'),str(source/'reedglass-optional-pair-31db.json')],text=True,timeout=10)
        print(result.strip())
        map02=os.environ.get('ORIGINS_MAP02C_COMPARE');map31=os.environ.get('ORIGINS_MAP31DB_COMPARE')
        if map02 and map31:
            for mode,name in (('eight','guardian_multi_arenas-full-v3-physical-commercial.json'),('reedglass-solo','reedglass-canonical-solo-31db.json'),('reedglass-optional','reedglass-optional-pair-31db.json')):
                checked=w/('late-'+name)
                subprocess.run([sys.executable,str(source/'build_31db_separate_guardian_scope.py'),'--base',map02,'--later',map31,
                    '--scope',mode,'--out',str(checked)],check=True,timeout=20)
                if checked.read_bytes()!=(source/name).read_bytes():raise ValueError('changed separate current 31db scope '+name)

        subprocess.run([sys.executable,str(source/'test_31db_stage_packset_installation.py')],check=True,timeout=40)
        subprocess.run([sys.executable,str(native/'test_late_guardian_stage_review_reader.py')],check=True,timeout=15)
        subprocess.run([sys.executable,str(native/'test_limited_solo_review_reader.py')],check=True,timeout=15)
        subprocess.run([sys.executable,str(native/'test_reedglass_solo_fixture_promotion.py')],check=True,timeout=15)
        subprocess.run([sys.executable,str(reedglass/'test_level36_solo_fallback_scope.py')],check=True,timeout=30)
        subprocess.run([sys.executable,str(reedglass/'test_stage33_guardian_witnesses.py')],check=True,timeout=30)
        subprocess.run([sys.executable,str(reedglass/'test_stage33_return_geometry.py')],check=True,timeout=120)
        subprocess.run([sys.executable,str(reedglass/'test_stage33_egg_geometry.py')],check=True,timeout=30)
        subprocess.run([sys.executable,str(reedglass/'test_stage33_nine_puzzle_overlay.py')],check=True,timeout=120)
        subprocess.run([sys.executable,str(reedglass/'test_stage33_reed_current_profile_review.py')],check=True,timeout=30)
        subprocess.run([sys.executable,str(reedglass/'test_stage33_lower_pair_scenario_review.py')],check=True,timeout=30)
        stage33spool=w/'native33-spool-fixture'
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.Stage33NativeEventSpoolTest',str(stage33spool)],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.Stage33SoloGuardianEventExporterTest',str(stage33spool)],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.Stage33PairGuardianEventExporterTest',str(stage33spool)],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.Stage33ReturnEventExporterTest',str(stage33spool),str(reedglass/'stage33-native-return-geometry.json')],text=True,timeout=15)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.Stage33EggEventExporterTest',str(stage33spool),str(reedglass/'stage33-capstone-contact-geometry.json')],text=True,timeout=15)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.Stage33SurveyProgressWitnessTest',str(reedglass/'stage33-survey-anchor-review.json')],text=True,timeout=15)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianReedglassCurrentPairReviewTest',str(reedglass/'reedglass-stage33-reed-current-profile-review.json')],text=True,timeout=15)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianStage33LowerRealmPairReviewTest',str(reedglass/'moraine-stage33-rime-watch-profile-review.json'),str(reedglass/'cinderline-stage33-warm-ash-profile-review.json')],text=True,timeout=15)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.Stage33LimitedRootScenarioReviewTest',str(reedglass/'stage33-l3-limited-root-scenario-policy-review.json')],text=True,timeout=15)
        print(result.strip())
        pair33args=[str(reedglass/'guardian_multi_arenas-full-v3-physical-commercial-stage33.json')]
        if os.getenv('ORIGINS_STAGE33_GUARDIAN'):pair33args.append(os.environ['ORIGINS_STAGE33_GUARDIAN'])
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianStage33PairGeometryTest',*pair33args],text=True,timeout=20)
        print(result.strip())
        subprocess.run([sys.executable,str(ROOT/'encounters/test_native_stage33_scheduler.py')],check=True,timeout=30,
            env=dict(os.environ,ORIGINS_NATIVE33_SPOOL_FIXTURE=str(stage33spool)))
        for check in ('GuardianStage33BalanceDraftTest','GuardianStage33FixedDamageDraftTest'):
            result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
                'origins.nativeproof.'+check],text=True,timeout=10)
            print(result.strip())
        subprocess.run([sys.executable,str(reedglass/'test_stage33_stock_guardian_balance.py')],check=True,timeout=30)
        late_args=[str(source/'31db-stage31-packset-preflight.json'),str(source/'31db-stage32-packset-preflight.json')]
        archives=[os.getenv('ORIGINS_LATE_STAGE31'),os.getenv('ORIGINS_LATE_STAGE32')]
        if all(archives):late_args+=archives
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiLateInstalledWorldTrustTest',*late_args],text=True,timeout=30)
        print(result.strip())

        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiSessionTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiSignedDraftTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianMultiChoiceAITest'],text=True,timeout=10)
        print(result.strip())
        for klass in ('GuardianMultiNativeBridgeTest','GuardianMultiReviewSpoolTest','GuardianMultiPrivateHostTest','GuardianMultiApprovalProviderTest','GuardianMultiInstalledWorldTrustTest'):
            result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
                'origins.nativeproof.'+klass],text=True,timeout=10)
            print(result.strip())
        bridge=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(out),'origins.nativeproof.GuardianMultiNativeBridge'],text=True,timeout=20)
        if bridge.count('BattleRegistry.startBattle:')!=1:
            raise ValueError('Expected exactly one explicit guarded registry call')
        for token in ('BATTLE_STARTED_POST','BATTLE_ENDED','BATTLE_VICTORY','GuardianMultiReviewSpool.claimDispatch'):
            if token not in bridge:raise ValueError('Missing typed native bridge '+token)
        for token in ('BattleRegistry.closeBattle','awardExperience','setCurrentHealth','setBattleId'):
            if token in bridge:raise ValueError('Native bridge must not end combat or mutate gameplay '+token)
        subprocess.run([sys.executable,str(native/'test_symmetric_guardian_spool.py')],check=True,timeout=10)
        choice=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(out),'origins.nativeproof.GuardianMultiChoiceAI'],text=True,timeout=20)
        for token in ('setActionResponses','writeShowdown','setMustChoose','setRequest','onInitialize'):
            if token in choice:raise ValueError('Symmetric tactical choice must leave dispatch to stock actor: '+token)
        subprocess.run([sys.executable,str(native/'test_symmetric_guardian_reservation.py')],check=True,timeout=10)
        subprocess.run([sys.executable,str(native/'test_symmetric_guardian_full_map.py')],check=True,timeout=30)
        subprocess.run([sys.executable,str(native/'test_symmetric_guardian_fixture_promotion.py')],check=True,timeout=30)
        subprocess.run([sys.executable,str(native/'test_symmetric_guardian_faction_promotion.py')],check=True,timeout=30)
        subprocess.run([sys.executable,str(native/'test_symmetric_guardian_review.py')],check=True,timeout=10)
        roster=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(out),'origins.nativeproof.GuardianMultiRoster'],text=True,timeout=20)
        for token in ('BattleRegistry.startBattle','BattleBuilder.pve','setCurrentHealth','setBattleId'):
            if token in roster:raise ValueError('Roster proposal may not start or mutate battle: '+token)
        # Generated only inside this disposable bytecode-check classpath. Never
        # copied to the Fabric mod metadata or a deployed server.
        (out/'origins.guardian-multi-hp.offline-test.mixins.json').write_text(json.dumps({
            'required':True,'minVersion':'0.8.7','package':'origins.nativeproof.guardianmixins',
            'compatibilityLevel':'JAVA_21','mixins':['GuardianMultiDamageMixin','GuardianMultiHealMixin',
                'GuardianMultiInstructionMixin','GuardianMultiSetterMixin','GuardianMultiFaintMixin'],'injectors':{'defaultRequire':1}}))
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'GuardianMultiHpTransformCheck'],text=True,timeout=30)
        print(result.strip())
        view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(out),'origins.nativeproof.GuardianMultiEvidence'],text=True,timeout=20)
        heal_path=view.split('boolean beforeHealWrite(',1)[1].split('boolean afterHealWrite(',1)[0]
        heal_targets=view.split('boolean healTargets(',1)[1].split('boolean beforeHpWrite(',1)[0]
        if 'healTargets:' not in heal_path or 'spreadAllyHeal:' not in heal_targets or 'targets:' not in heal_targets:
            raise ValueError('Native heal closure must dispatch through exact ally-spread target gate')
        if not any('iconst_1' in line and 'targets:' in heal_targets.split(line,1)[1][:180]
                   for line in heal_targets.splitlines()):
            raise ValueError('Life Dew must select ally rather than damage spread validation')
        view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            '-classpath',str(out),'origins.nativeproof.GuardianChoiceAI'],text=True,timeout=20)
        for token in ('setActionResponses','writeShowdown','setMustChoose','setRequest','onInitialize'):
            if token in view:raise ValueError('Guardian AI must leave dispatch to stock actor: '+token)
        from verify_selected_guardian_runtime_abi import verify as verify_selected
        selected=verify_selected(ROOT,w,out,cp,artifacts,java)
        print(json.dumps(selected,indent=2))
        package=None
        if candidate_out is not None:
            compiler=subprocess.check_output([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-version'],text=True,timeout=10).strip()
            package=build_candidate_library(out,table,catalog,PINS,KOTLIN,compiler,candidate_out,candidate_proof_out)
            print(json.dumps(package,indent=2))
        solo_package=None
        if solo_candidate_out is not None:
            compiler=subprocess.check_output([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-version'],text=True,timeout=10).strip()
            solo_package=build_solo_candidate_library(out,table,catalog,PINS,KOTLIN,compiler,solo_candidate_out,solo_proof_out)
            print(json.dumps(solo_package,indent=2))

        print(json.dumps({'candidateLibrary':package,'combinedSoloReviewLibrary':solo_package,'readOnlyTypedCompile':True,'nativeObservationExecuted':False,'battleStarted':False,'proposalStartGateOffline':True,'guardianTacticsOffline':True,'guardianChoiceAbiOffline':True,'guardianMultiAbiOffline':True,'guardianMagikarpScenarioCloneAbiOffline':True,'guardianBundledEngineSimulation':True,'guardianMultiHpTransformOffline':True,'guardianMultiRosterOffline':True,'guardianMultiReviewOffline':True,'guardianMultiSeatOffline':True,'guardianMultiArenaOffline':True,'guardianMultiFullMapOffline':True,'guardianMultiSessionOffline':True,'guardianMultiSignedDraftOffline':True,'guardianMultiFullMapDraftReviewOffline':True,'guardianMultiFixturePromotionOffline':True,'guardianMultiFactionFixtureOffline':True,'guardianMultiChoiceOffline':True,'guardianMultiNativeBridgeOffline':True,'guardianMultiPrivateHostOffline':True,'guardianMultiOperatorApprovalOffline':True,'guardianMultiInstalledWorldTrustOffline':True,'guardianMultiSpoolOffline':True,
                          'authorization':False,'cobblemon':PINS['cobblemon'],'officialServer':PINS['mojang'],
                          'remappedReferenceSha256':sha(remapped.read_bytes())},indent=2))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',required=True,type=Path)
    p.add_argument('--typed-inputs',required=True,type=Path)
    p.add_argument('--java',default='java')
    p.add_argument('--candidate-jar-out',type=Path)
    p.add_argument('--candidate-proof-out',type=Path)
    p.add_argument('--engine-study-out',type=Path)
    p.add_argument('--solo-candidate-jar-out',type=Path)
    p.add_argument('--solo-candidate-proof-out',type=Path)
    a=p.parse_args()
    if a.candidate_proof_out and not a.candidate_jar_out:p.error("--candidate-proof-out requires --candidate-jar-out")
    if a.solo_candidate_proof_out and not a.solo_candidate_jar_out:p.error("--solo-candidate-proof-out requires --solo-candidate-jar-out")
    verify(a.catalog,a.typed_inputs,a.java,a.candidate_jar_out,a.candidate_proof_out,a.engine_study_out,a.solo_candidate_jar_out,a.solo_candidate_proof_out)
