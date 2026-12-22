"""Compile selected corrected Guardian spawn/dispatch/completion source against exact
released native API. Pure selected scope/geometry tests only, never load native
PokemonEntity in detached JVM (Fabric access widener requires actual boot).
Called from the existing remapped guardian ABI verifier with its pinned outputs."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import os,subprocess,json
PINS={'fabric-api-base-0.116.19.jar':'1545568e9d0cc22df4e9e37938e69cac5690bfaf8120e05b44d9f3b0e2efb800',
      'fabric-lifecycle-events-v1-0.116.19.jar':'e08712317c3040d5f7d6fe094a15a23df670947d9386b511f9ed9fdffc9b6704'}
FABRIC='45eaea339da225d036151f1781566fd57359679f565e4677e040e448617db86d'
COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
def h(v):return sha256(v).hexdigest()
def verify(root,work,legacy_classes,classpath,artifacts,java):
    root=Path(root);work=Path(work);artifacts=Path(artifacts);out=work/'selected-classes';out.mkdir()
    fabric=artifacts/'fabric.jar';cobblemon=artifacts/'cobblemon.jar'
    if h(fabric.read_bytes())!=FABRIC or h(cobblemon.read_bytes())!=COBBLEMON:raise ValueError('wrong selected native released input')
    extra=[]
    with ZipFile(fabric) as z:
        for name,pin in PINS.items():
            raw=z.read('META-INF/jars/'+name)
            if h(raw)!=pin:raise ValueError('wrong selected Fabric API '+name)
            f=work/name;f.write_bytes(raw);extra.append(f)
    def javap(clazz):
        return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(cobblemon),clazz],text=True,timeout=20)
    props=javap('com.cobblemon.mod.common.api.pokemon.PokemonProperties')
    for token in ('Pokemon.initialize:','createEntity(net.minecraft.class_1937, net.minecraft.class_3222)','PokemonEntity."<init>"','applyCustomProperties:'):
        if token not in props:raise ValueError('selected native factory ABI changed: '+token)
    move=javap('com.cobblemon.mod.common.api.moves.MoveSet')
    if 'setMove(int, com.cobblemon.mod.common.api.moves.Move)' not in move:raise ValueError('selected exact native move slot ABI')
    battle=javap('com.cobblemon.mod.common.battles.BattleRegistry')
    if 'startBattle(com.cobblemon.mod.common.battles.BattleFormat' not in battle:raise ValueError('selected native battle dispatcher ABI')
    native=root/'wildlife/native';renew=native/'renewable_population';source=root/'encounters/native_pair'
    files=[native/f'{x}.java' for x in ('GuardianStage33LaterSelectionReview','GuardianStage33LaterSelectionReviewTest','GuardianStage33SoloSelectionReview','GuardianStage33SoloSelectionReviewTest','GuardianSelectedNativeScope','GuardianSelectedNativeScopeTest','GuardianSelectedSpawnHost','GuardianSelectedChoiceAI','GuardianSelectedBattleSession','GuardianSelectedCompletion')]
    files.extend(renew/f'{x}.java' for x in ('FiftyRegionalAdmission','FiftyStage33Roster','FiftyStage33NativeInventory'))
    cp=os.pathsep.join(map(str,(legacy_classes,classpath,*extra)))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(out),*map(str,files)],check=True,timeout=70)
    run_cp=os.pathsep.join((str(out),cp));checks={}
    rows=[
      ('GuardianStage33LaterSelectionReviewTest',[source/'stage33-nine-guardian-development-selection.json']),
      ('GuardianStage33SoloSelectionReviewTest',[source/'stage33-six-accessible-solo-development-selection.json',source/'level36-stock-solo-fallback-31db-stage33.json',source/'reedglass-canonical-solo-31db-stage33.json']),
      ('GuardianSelectedNativeScopeTest',[source])]
    for test,args in rows:
        result=subprocess.check_output([java,'-ea','-cp',run_cp,'origins.nativeproof.'+test,*map(str,args)],text=True,timeout=30)
        checks[test]=result.strip()
    return dict(schema='origins/selected-guardian-native-typed-abi/1',source={f.name:h(f.read_bytes()) for f in files},checks=checks,actualNativeServer=False,actualNativeSpawn=False,actualNativeBattle=False,actualAuthenticatedClient=False,registered=False,activation=False,separateClasses=True,packagedIntoHistoricalLibrary=False)
