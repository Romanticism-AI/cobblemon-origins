"""Check exact transformed bytecode emitted by the test-only Mixin transformer.

The native collision dispatcher BCI changes because the extra redirect is
actually present. An old 1081 witness silently misses the real 1090 callback.
"""
import argparse,subprocess
from pathlib import Path

def disassemble(cp,name,java):
    return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(cp),name],text=True,timeout=30)

def unique(text,at,needle):
    rows=[line for line in text.splitlines() if line.strip().startswith(f'{at}:') and needle in line]
    if len(rows)!=1:raise ValueError(f'exact one native instruction required: {at} {needle}')

def verify(out,java='java'):
    b=disassemble(out,'com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity',java)
    collision=b.split(' protected void method_7454(',1)[1].split('\n  private ',1)[0]
    unique(collision,162,'origins$stockCatchability')
    unique(collision,1090,'EventObservable.emit:([Ljava/lang/Object;)V')
    caught=b.split(' shakeBall$lambda$0(',1)[1].split('\n  private ',1)[0]
    unique(caught,28,'PokemonEntity.method_31472:()V')
    unique(caught,32,'method_31472:()V')
    unique(caught,141,'PlayerPartyStore.add:')
    unique(caught,263,'EventObservable.emit:([Ljava/lang/Object;)V')
    item=disassemble(out,'com.cobblemon.mod.common.item.PokeBallItem',java)
    use=item.split(' method_7836(',1)[1].split('\n  private ',1)[0]
    unique(use,18,'origins$denyWrongPaidHand')
    unique(use,102,'origins$witnessDebit')
    throw=item.split(' throwPokeBall(',1)[1].split('\n  private ',1)[0]
    unique(throw,159,'origins$witnessLaunch')
    drop=b.split(' drop();',1)[1].split('\n  public ',1)[0]
    unique(drop,6,'method_31472:()V')
    unique(drop,101,'origins$missDrop')
    pickup=disassemble(out,'net.minecraft.class_1542',java)
    collide=pickup.split(' method_5694(',1)[1].split('\n  public ',1)[0]
    for offset,token in ((3,'origins$beforeMissPickup'),(19,'origins$afterMissPickup'),
            (72,'method_7394:'),(93,'method_31472:'),(123,'origins$afterMissPickup')):
        unique(collide,offset,token)
    merge=pickup.split(' method_18006(',1)[1].split('\n  public ',1)[0]
    unique(merge,5,'origins$missMerge')
    replace=pickup.split(' method_6979(',1)[1].split('\n  public ',1)[0]
    unique(replace,3,'origins$missReplacement')
    challenge=disassemble(out,'com.cobblemon.mod.common.net.serverhandling.ChallengeHandler',java)
    packet=challenge.split(' handle(com.cobblemon.mod.common.net.messages.server.BattleChallengePacket',1)[1].split('\n  private ',1)[0]
    for offset,token in ((18,'origins$denyManagedCaptureChallenge'),(48,'origins$withholdV2OrdinaryFirstPacket'),
            (245,'BattleBuilder.pve$default'),(276,'origins$observeV2OrdinaryRejection')):
        unique(packet,offset,token)
    world=disassemble(out,'net.minecraft.class_3218',java)
    save=world.split(' method_14176(',1)[1].split('\n  private ',1)[0]
    for offset,token in ((15,'origins$observeModeV2OrdinaryFlush'),(69,'method_31836:()V'),(87,'origins$observeModeV2OrdinaryFlush')):
        unique(save,offset,token)
    adapter=disassemble(out,'com.cobblemon.mod.common.api.storage.adapter.flatfile.OneToOneFileStoreAdapter',java)
    save=adapter.split(' void save(java.lang.Class',1)[1].split('\n  public ',1)[0]
    for offset,token in ((68,'save:(Ljava/io/File;Ljava/lang/Object;)'),(99,'FilesKt.copyTo'),(105,'File.delete'),(114,'origins$observeOnlineStore')):
        unique(save,offset,token)
    print('PASS exact native online storage original serialize68/copy99/delete105 and observer114')
    print('PASS transformed collision 162/1090, caught 263, pre-use 18, debit 102, launch 159; drop/pickup/merge guards; challenge 18/48/245/276; flush 15/69/87; no game class loading')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('transformed',type=Path);p.add_argument('--java',default='java');a=p.parse_args();verify(a.transformed,a.java)
