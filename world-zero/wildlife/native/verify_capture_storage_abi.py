"""Read-only bytecode assertions for the exact released native cache/slot adapter."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,subprocess
PIN='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
def inspect(jar,compiled):
    if sha256(jar.read_bytes()).hexdigest()!=PIN:raise ValueError('wrong released Cobblemon jar')
    def dump(cp,name):
        return subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(cp),name],text=True,timeout=30)
    def need(ok,msg):
        if not ok:raise ValueError(msg)
    factory=dump(jar,'com.cobblemon.mod.common.api.storage.factory.FileBackedPokemonStoreFactory')
    cache=factory.split(' T getStore(',1)[1].split('getStore$default',1)[0]
    need(0<=cache.find('StoreCache.getCacheMap:')<cache.find('Map.get:')<cache.find('FileStoreAdapter'),'lazy factory boundary')
    manager=dump(jar,'com.cobblemon.mod.common.api.storage.PokemonStoreManager')
    sync=manager.split('public void onPlayerDataSync',1)[1].split('public void onPlayerDisconnect',1)[0]
    need(0<=sync.find('getParties:')<sync.find('getPCs:'),'normal sync no longer loads both')
    box=dump(jar,'com.cobblemon.mod.common.api.storage.pc.PCBox')
    need('bipush        30' in box and 'List.indexOf:' in box,'native box capacity/order')
    native=dump(jar,'com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity')
    emit=native.split('private static final kotlin.Unit shakeBall$lambda$0',1)[1].split('private static final java.lang.Boolean shakeBall$lambda$1',1)[0]
    need(0<=emit.find('PlayerPartyStore.add:')<emit.find('PokemonCapturedEvent."<init>"')<emit.find('EventObservable.emit:'),'capture emitted before store add')
    need('Field capturingPokemon:' in native and 'getCapturingPokemon()' in native,'native original target access changed')
    typed=dump(compiled,'origins.nativeproof.NativeOwnedStorageWitness')
    for token in ('storeCaches','cacheMap','PCStore.getBackupStore:','PCBox.get:','PlayerPartyStore.get:',
                  'Pokemon.getStoreCoordinates:','StoreCoordinates.getStore:','StoreCoordinates.getPosition:',
                  'StoreCoordinates.get:','Snapshot.same:'):
        need(token in typed,'missing typed owner witness: '+token)
    for forbidden in ('PokemonStoreManager.getParty:','PokemonStoreManager.getPC:',
                      'FileBackedPokemonStoreFactory.getStore:','FileBackedPokemonStoreFactory.save:',
                      'PokemonStore.set:','PokemonStore.loadFrom','PCStore.set:','PlayerPartyStore.set:'):
        need(forbidden not in typed,'typed reader contains a mutator/lazy load: '+forbidden)
    observer=dump(compiled,'origins.nativeproof.NativeCaptureInspection')
    for token in ('getCapturingPokemon','exactCaptureTarget:','sameOwned','inspectOwned','consumeDebit','SignedPopulationCaptureExclusion.omits:'):
        need(token in observer,'missing callback custody: '+token)
    return {'releasedJar':PIN,'typedCacheOnly':True,'ordinaryDataSyncLoadsBothStores':True,
            'nativeAddBeforeCapturedSignal':True,'physicalSlotCoordinatesAndBackup':True,'actualTargetAliasBoundary':True,
            'liveCapture':False,'liveRestart':False,'nativeSaveAuthority':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--jar',type=Path,required=True);p.add_argument('--compiled',type=Path,required=True)
    a=p.parse_args();print(json.dumps(inspect(a.jar,a.compiled),indent=2))
