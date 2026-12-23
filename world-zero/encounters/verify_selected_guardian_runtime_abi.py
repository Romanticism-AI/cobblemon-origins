"""Compile selected corrected Guardian spawn/dispatch/completion source against exact
released native API. Pure selected scope/geometry tests only, never load native
PokemonEntity in detached JVM (Fabric access widener requires actual boot).
Called from the existing remapped guardian ABI verifier with its pinned outputs."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import os,subprocess,json,importlib.util,io
PINS={'fabric-api-base-0.116.19.jar':'1545568e9d0cc22df4e9e37938e69cac5690bfaf8120e05b44d9f3b0e2efb800',
      'fabric-lifecycle-events-v1-0.116.19.jar':'e08712317c3040d5f7d6fe094a15a23df670947d9386b511f9ed9fdffc9b6704',
      'fabric-events-interaction-v0-0.116.19.jar':'0c1d9c2a195f71d4afa9f7095f74d44131cdd0aa504ca21c12b5270c7751920a'}
FABRIC='45eaea339da225d036151f1781566fd57359679f565e4677e040e448617db86d'
COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
def h(v):return sha256(v).hexdigest()
def verify(root,work,legacy_classes,classpath,artifacts,java):
    root=Path(root);work=Path(work);artifacts=Path(artifacts);out=work/'selected-classes';out.mkdir()
    fabric=artifacts/'fabric.jar';cobblemon=artifacts/'cobblemon.jar'
    if h(fabric.read_bytes())!=FABRIC or h(cobblemon.read_bytes())!=COBBLEMON:raise ValueError('wrong selected native released input')
    with ZipFile(cobblemon) as released:
        camerupt_raw=released.read('data/cobblemon/species/generation3/camerupt.json')
        camerupt=json.loads(camerupt_raw);hb=camerupt['hitbox'];scale=camerupt['baseScale']
        if hb!={'fixed':False,'height':1.5,'width':2} or scale!=1.2:raise ValueError('selected Ashen native Alpha shape changed')
        alpha=1.1+.8*.5**max(.25,min(5,max(hb['height'],hb['width'])*scale))
        alpha_size=[hb['width']*scale*alpha,hb['height']*scale*alpha]
        if not 3<alpha_size[0]<3.05 or not 2.20<alpha_size[1]<2.30:raise ValueError('selected Ashen Alpha footprint invalid')
        with ZipFile(io.BytesIO(released.read('data/cobblemon/showdown.zip'))) as stock:
            alpha_rules=stock.read('data/mods/cobblemon/rulesets.js')
            alpha_conditions=stock.read('data/mods/cobblemon/conditions.js')
            if b'pokemon === this.sides[1].active[0]' not in alpha_rules or b'pokemon.addVolatile("alphaboost")' not in alpha_rules or b'Math.floor(target.level / 10) + 1' not in alpha_conditions:raise ValueError('stock random Alpha rule changed')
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
    pokemon=javap('com.cobblemon.mod.common.pokemon.Pokemon')
    entity=javap('com.cobblemon.mod.common.entity.pokemon.PokemonEntity')
    delegate=javap('com.cobblemon.mod.common.entity.pokemon.PokemonServerDelegate')
    alpha_method=pokemon.split('private final float getAlphaScaleMultiplier();',1)[1].split('private final',1)[0]
    for token in ('FormData.getHitbox:','FormData.getBaseScale:', 'double 5.0d','double 0.25d','double 1.1d','double 0.8d','double 0.5d','Math.pow:'):
        if token not in alpha_method:raise ValueError('native Ashen Alpha effective-size ABI changed: '+token)
    if 'getAlphaScaleMultiplier:' not in pokemon.split('float getEffectiveScale();',1)[1].split('private final',1)[0] or 'Pokemon.getEffectiveScale:' not in entity:raise ValueError('native Alpha size not applied')
    active=pokemon.split('PokemonEntity getEntity();',1)[1].split('public final',1)[0]
    delegate_tick=delegate.split('void tick(com.cobblemon.mod.common.entity.pokemon.PokemonEntity);',1)[1].split('public ',1)[0]
    for token in ('ActivePokemonState','aconst_null'):
        if token not in active:raise ValueError('native guardian association ABI changed: '+token)
    if not all(token in delegate_tick for token in ('55: new','SentOutState','66: invokevirtual','Pokemon.setState:')) or 'PokemonSideDelegate.tick:' not in entity:raise ValueError('native guardian first-entity-tick lifecycle changed')
    faint=javap('com.cobblemon.mod.common.battles.interpreter.instructions.FaintInstruction')
    actor=javap('com.cobblemon.mod.common.battles.actor.PokemonBattleActor')
    member=javap('com.cobblemon.mod.common.battles.pokemon.BattlePokemon')
    if not all(token in faint for token in ('Pokemon.setCurrentHealth:','PokemonEntity.recallWithAnimation:')) or 'BattlePokemon.getEntity:' not in actor or 'Pokemon.getEntity:' not in member:raise ValueError('stock faint entity association ABI changed')
    move=javap('com.cobblemon.mod.common.api.moves.MoveSet')
    if 'setMove(int, com.cobblemon.mod.common.api.moves.Move)' not in move:raise ValueError('selected exact native move slot ABI')
    battle=javap('com.cobblemon.mod.common.battles.BattleRegistry')
    if 'startBattle(com.cobblemon.mod.common.battles.BattleFormat' not in battle:raise ValueError('selected native battle dispatcher ABI')
    native=root/'wildlife/native';renew=native/'renewable_population';source=root/'encounters/native_pair'
    remapped=Path(classpath.split(os.pathsep)[0]);spec=importlib.util.spec_from_file_location('selected_native_save_abi',renew/'verify_save_abi.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);flush=module.verify(remapped)
    pass_abi=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(remapped),'net.minecraft.class_1269'],text=True,timeout=20)
    if 'String PASS' not in pass_abi or 'Field field_5811:Lnet/minecraft/class_1269;' not in pass_abi.split('String PASS',1)[1][:400]:raise ValueError('selected native use callback PASS ABI changed')
    files=[native/f'{x}.java' for x in ('GuardianStage33LaterSelectionReview','GuardianStage33LaterSelectionReviewTest','GuardianStage33SoloSelectionReview','GuardianStage33SoloSelectionReviewTest','GuardianSelectedNativeScope','GuardianSelectedNativeScopeTest','GuardianSelectedSpawnHost','GuardianSelectedChoiceAI','GuardianSelectedBattleSession','GuardianSelectedInterruption','GuardianSelectedCompletion','GuardianSelectedRetirement','GuardianSelectedIdleAbsence','GuardianSelectedRuntimeBridge')]
    files.extend(renew/f'{x}.java' for x in ('FiftyRegionalAdmission','FiftyStage33Roster','FiftyStage33NativeInventory'))
    files.extend(native/'dungeon_reward'/f'{x}.java' for x in ('FactionHealthNativeLease','FactionHealthNativeLeaseTest','SelectedFactionHealthLease','SelectedFactionHealthLeaseTest'))
    cp=os.pathsep.join(map(str,(legacy_classes,classpath,*extra)))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(out),*map(str,files)],check=True,timeout=70)
    run_cp=os.pathsep.join((str(out),cp));checks={}
    rows=[
      ('GuardianStage33LaterSelectionReviewTest',[source/'stage33-nine-guardian-development-selection.json']),
      ('GuardianStage33SoloSelectionReviewTest',[source/'stage33-six-accessible-solo-development-selection.json',source/'level36-stock-solo-fallback-31db-stage33.json',source/'reedglass-canonical-solo-31db-stage33.json']),
      ('GuardianSelectedNativeScopeTest',[source]),('FactionHealthNativeLeaseTest',[]),('SelectedFactionHealthLeaseTest',[])]
    for test,args in rows:
        result=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',run_cp,'origins.nativeproof.'+test,*map(str,args)],text=True,timeout=30)
        checks[test]=result.strip()
    return dict(schema='origins/selected-guardian-native-typed-abi/1',source={f.name:h(f.read_bytes()) for f in files},checks=checks,exactNativeSaveFlushAbi=flush,stockFirstEntityTickAssociation=True,stockFaintAssociationRetained=True,ashenAlphaBodyWitnessCells=100,ashenAlphaStockSpeciesSha256=h(camerupt_raw),ashenAlphaStockWidthHeight=alpha_size,selectedUsesNativeAlphaIdentity=True,selectedUsesStockRandomWildAlphaRule=False,stockAlphaRuleSha256=h(alpha_rules),stockAlphaConditionsSha256=h(alpha_conditions),actualNativeServer=False,actualNativeSpawn=False,actualNativeBattle=False,actualAuthenticatedClient=False,registered=False,activation=False,separateClasses=True,packagedIntoHistoricalLibrary=False)
