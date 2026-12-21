"""Exact released native bytecode evidence for why storage callbacks are not durable saves."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,re,subprocess
from zipfile import ZipFile
COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
MINECRAFT='a963341142df7304e2b0abbf365a379f698840709ea08a1154b44d7a54e63e86'
OFFICIAL='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
OFFICIAL_INNER='c301de10f575027d13eac18c7f34409d60648cf56a35d566aa1f530ff617840a'
LOADER='d0c5a082e07410aaff9de7ab196aa6b4236002870f9ba3ad5c1260fcce5110ad'
INTERMEDIARY='e8bd6a4c39e235ee2dc73063558610775c72a2572fa0c6b32915b149074012a6'
REMAPPER_SOURCE='b7198a52b44bd1ce14a950baacf430ed05e13c2a1fe2669f74c016fd7df74961'
# Sorted names and exact uncompressed bytes, not ZIP metadata. The aggregate
# covers ALL 6,148 remapped class files, including the specific ABI subjects.
CLASS_COUNT=6148
CLASS_DIGEST='adbb205e26b11a7e954b5e7fbc752c389ca4fcd435a8c692a5b5501bb0306788'
MEMBER_COUNT=13291
MEMBER_DIGEST='1e613d5a86f6df19e5b400ac8567d181b124927528f54dba8b285eaac9d5da21'
SUBJECTS={
 'net/minecraft/class_4844.class':'30962392606e67bb67e518b153405647e5526a36911143c5bf7b09e8c23d0211',
 'net/minecraft/server/MinecraftServer.class':'b5aa6e85cebdfecdfcf658290d45b62491d78a487d4998c96fc183bc2f681815',
 'net/minecraft/class_32$class_5143.class':'c4e7f4c7a3ec5cad3505acdd5a4f4eb1a4a90b578ee4d7df0579efd959ce118a',
 'net/minecraft/class_2507.class':'8412b219975dac7bde8599be12bb755da16a51b9c02c4d7be5fff4edd09863a8',
 'net/minecraft/class_2509.class':'68f0383b0bbfe1e7b171645e1015222b56f090df4218888f973b8abf7352ddf8',
 'net/minecraft/class_2487.class':'653a98207256e45d14bc63a0c3359b310085b6dbdf274f63ed321657dba99690',
 'net/minecraft/class_156.class':'538d5217ea200de553e35c4a9d3d2bb05b6b890af9bcb3914166e7b5bc5ce542',
 'net/minecraft/class_3542.class':'40ca8c032675b2a86140efc96ee7c3db3a784e44a6ada5dd9d4d7e95fee5da9b',
}
def remap_identity(minecraft,official=None,loader=None,intermediary=None,remapper_source=None):
    actual=sha256(minecraft.read_bytes()).hexdigest()
    if actual==MINECRAFT and not any((official,loader,intermediary,remapper_source)):
        return 'historical-exact-archive',actual
    inputs=((official,OFFICIAL),(loader,LOADER),(intermediary,INTERMEDIARY),(remapper_source,REMAPPER_SOURCE))
    if any(p is None or sha256(p.read_bytes()).hexdigest()!=pin for p,pin in inputs):
        raise ValueError('fresh remap requires actual exact official wrapper, loader, intermediary and remapper source')
    with ZipFile(official) as z:
        if sha256(z.read('META-INF/versions/1.21.1/server-1.21.1.jar')).hexdigest()!=OFFICIAL_INNER:
            raise ValueError('official server inner mismatch')
    with ZipFile(minecraft) as z:
        members=sorted(z.namelist());names=[n for n in members if n.endswith('.class')]
        if len(members)!=MEMBER_COUNT or len(set(members))!=len(members) or len(names)!=CLASS_COUNT or sha256('\n'.join(members).encode()).hexdigest()!=MEMBER_DIGEST:
            raise ValueError('remapped member set differs from reviewed native release')
        combined=sha256()
        for n in names:
            code=sha256(z.read(n)).digest()
            if n in SUBJECTS and code.hex()!=SUBJECTS[n]:raise ValueError('native ABI subject class differs')
            combined.update(n.encode());combined.update(b'\0');combined.update(code)
        if combined.hexdigest()!=CLASS_DIGEST:raise ValueError('native remapped class content differs')
    return 'fresh-official-inputs-exact-class-content',actual
def verify(cobblemon,minecraft,official=None,loader=None,intermediary=None,remapper_source=None):
    if sha256(cobblemon.read_bytes()).hexdigest()!=COBBLEMON:raise ValueError('wrong released Cobblemon')
    mode,actual=remap_identity(minecraft,official,loader,intermediary,remapper_source)
    def dump(jar,name,verbose=False):
        return subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
            *(['-v'] if verbose else []),'-classpath',str(jar),name],text=True,timeout=30)
    def need(ok,msg):
        if not ok:raise ValueError(msg)
    def order(body,*tokens):
        idx=[body.find(t) for t in tokens]
        need(all(i>=0 for i in idx) and idx==sorted(set(idx)),'native ordering changed')
    factory=dump(cobblemon,'com.cobblemon.mod.common.api.storage.factory.FileBackedPokemonStoreFactory')
    save=factory.split('public final void saveAll(',1)[1].split('public final boolean isCached',1)[0]
    order(save,'FileStoreAdapter.serialize:','Set.clear:','ExecutorService.execute:')
    stop=factory.split('public void shutdown(',1)[1].split('public void onPlayerDisconnect',1)[0]
    order(stop,'saveAll:','ExecutorService.shutdown:','ExecutorService.awaitTermination:','43: pop')
    need('30l' in stop,'native drain timeout changed')
    adapter=dump(cobblemon,'com.cobblemon.mod.common.api.storage.adapter.flatfile.OneToOneFileStoreAdapter',True)
    for token in (r'.temp',r'.old','copyTo$default','File.delete:','File.mkdirs:'):
        # javap prints literal backslash escape notation in bootstrap constants.
        need(token.replace(chr(1),'\\u0001') in adapter,'native file adapter shape changed: '+token)
    write=adapter.split('public void save(java.lang.Class',1)[1].split('public <E extends',1)[0]
    order(write,'File.createNewFile:','Method save:(Ljava/io/File;Ljava/lang/Object;)V','FilesKt.copyTo$default:',
          'File.delete:')
    need(write.count('FilesKt.copyTo$default:')==2,'native non-atomic copy shape changed')
    nbt=dump(cobblemon,'com.cobblemon.mod.common.api.storage.adapter.flatfile.NBTStoreAdapter')
    need('class_2507.method_30614:' in nbt,'native gzip writer changed')
    default=dump(cobblemon,'com.cobblemon.mod.common.config.CobblemonConfig')
    need('String nbt' in default and 'Field storageFormat:' in default,'default storage format changed')
    core=dump(cobblemon,'com.cobblemon.mod.common.Cobblemon')
    need('String pokemon' in core and 'NBTStoreAdapter."<init>":(Ljava/lang/String;ZZ)V' in core
         and 'PokemonStoreManager.unregisterAll:' in core,'root/stop storage ABI changed')
    for name,token in [('party.PartyStore','SlotCount'),('pc.PCStore','BackupStore'),('pc.PCBox','BoxWallpaper'),('BottomlessStore','Slot\\u0001')]:
        body=dump(cobblemon,'com.cobblemon.mod.common.api.storage.'+name,True)
        need(token in body and ('Slot\\u0001' in body if name!='pc.PCStore' else 'Box\\u0001' in body),'native stored slot format changed')
    p1=dump(cobblemon,'com.cobblemon.mod.common.util.codec.internal.PokemonP1')
    for t in ('String UUID','String Species','String FormId','class_4844.field_46588','FormData.formOnlyShowdownId:'):
        need(t in p1,'native specimen codec changed')
    p2=dump(cobblemon,'com.cobblemon.mod.common.util.codec.internal.PokemonP2')
    need('String CaughtBall' in p2 and 'String PokemonData' in p2 and 'getCUSTOM_PROPERTIES_CODEC:' in p2,'native stored ball/flag codec changed')
    props=dump(cobblemon,'com.cobblemon.mod.common.api.pokemon.PokemonProperties')
    need('Codec.list:' in props and 'Field CUSTOM_PROPERTIES_CODEC:' in props,'native stored property list changed')
    p3=dump(cobblemon,'com.cobblemon.mod.common.util.codec.internal.PokemonP3')
    need('String PokemonOriginalTrainerType' in p3 and 'String PokemonOriginalTrainer' in p3,'original trainer codec changed')
    form=dump(cobblemon,'com.cobblemon.mod.common.pokemon.FormData')
    need('String Normal' in form and 'formOnlyShowdownId()' in form,'standard form naming changed')
    trainer=dump(cobblemon,'com.cobblemon.mod.common.pokemon.OriginalTrainerType')
    need('Method name:()Ljava/lang/String;' in trainer and 'String PLAYER' in trainer,'trainer type encoding changed')
    uuid=dump(minecraft,'net.minecraft.class_4844')
    order(uuid.split('static {};',1)[1],'Codec.INT_STREAM','Field field_25122','Field field_46588')
    server=dump(minecraft,'net.minecraft.server.MinecraftServer')
    vanilla=server.split('public void method_3782();',1)[1].split('public ',1)[0]
    order(vanilla,'String Saving players','String Saving worlds','Method method_3723:(ZZZ)Z','class_3218.close:','class_32$class_5143.close:')
    need('Exception closing the level' in vanilla,'closed world exception path changed')
    level=dump(minecraft,'net.minecraft.class_32$class_5143')
    level_save=level.split('private void method_54538(',1)[1].split('public ',1)[0]
    order(level_save,'String level','Files.createTempFile:','class_2507.method_30614:','class_156.method_30626:','String Failed to save level')
    projectile=dump(cobblemon,'com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity')
    body=projectile.split('private static final kotlin.Unit shakeBall$lambda$0',1)[1].split('private static final java.lang.Boolean shakeBall$lambda$1',1)[0]
    order(body,'PokemonEntity.method_31472:','Method method_31472:','CompletableFuture.complete:','PlayerPartyStore.add:',
          'PokemonCapturedEvent."<init>"','EventObservable.emit:')
    need('putfield' not in body or 'Field capturingPokemon:' not in body,'capture target field cleared within callback')
    getter=projectile.split('getCapturingPokemon();',1)[1].split('public ',1)[0]
    need('getfield' in getter and 'Field capturingPokemon:' in getter,'native capturing target field read changed')
    return dict(cobblemon=COBBLEMON,minecraftRemapped=actual,remapIdentityMode=mode,reviewedClassContentSha256=CLASS_DIGEST,defaultNBT=True,
       realCallbackTargetDiscardBeforeAddAndEmit=True,captureTargetReferenceGetterRetained=True,
       dirtySetClearedBeforeAsyncSave=True,nativeShutdownIgnores30SecondDrainResult=True,
       nativeFileWriteCopiesTempAndOld=True,vanillaStopSavesThenClosesWorld=True,
       vanillaLevelTempAndReplacementFailureLogged=True,
       captureEventDurabilityProven=False,cleanStopAuthority=False,nativeRestartObserved=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--cobblemon',type=Path,required=True);p.add_argument('--minecraft',type=Path,required=True)
    for k in ('official','loader','intermediary','remapper-source'):p.add_argument('--'+k,type=Path)
    a=p.parse_args();print(json.dumps(verify(a.cobblemon,a.minecraft,a.official,a.loader,a.intermediary,a.remapper_source),indent=2))
