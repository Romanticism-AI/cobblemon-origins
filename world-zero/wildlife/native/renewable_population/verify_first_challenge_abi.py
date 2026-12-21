"""Actual released native ChallengeHandler/Config bytecode; no server or mixin mount."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import subprocess,sys,json
PINS={'com.cobblemon.mod.common.net.serverhandling.ChallengeHandler':'3b82f279c64f80c0456ed36d88690ef8d828b2a9612ffffff7ef316b483c6bf5','com.cobblemon.mod.common.config.CobblemonConfig':'0fab967f160334b18cb27dbc9e1ce34763edc3e9d043f5af21b40fa41c8130ff'}
def verify(jar):
    if sha256(jar.read_bytes()).hexdigest()!='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978':raise ValueError('wrong released native Cobblemon jar')
    with ZipFile(jar) as z:
        if any(sha256(z.read(k.replace('.','/')+'.class')).hexdigest()!=v for k,v in PINS.items()):raise ValueError('wrong exact native challenge class bytes')
    def dump(c):return subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(jar),c],text=True)
    ch=dump(next(iter(PINS)));cfg=dump(list(PINS)[1])
    order=['getTargetedEntityId:()I','getSelectedPokemonId:()Ljava/util/UUID;','getBattleWildMaxDistance:()F','PlayerExtensionsKt.canInteractWith:','PokemonEntity.canBattle:','BattleBuilder.pve$default:']
    if list(map(ch.index,order))!=sorted(map(ch.index,order)) or ch.count('BattleBuilder.pve$default:')!=1 or ch.count('BattleStartResult.ifErrored:')!=1 or ch.index('BattleStartResult.ifErrored:')<ch.index('BattleBuilder.pve$default:'):raise ValueError('actual challenge ABI control-flow changed')
    if 'float 12.0f' not in cfg[cfg.index('maxInsertedFossilItems:I'):cfg.index('putfield      #851')]:raise ValueError('wrong released wild battle range')
    return dict(classes=PINS,stockWildDistanceDefault=12,actualStockTargetPartyDistanceCanBattleOrder=True,managedHeadCandidateOnly=True,genuineStockErrorReturnObservedOnly=True,registered=False,live=False)
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1])),indent=2))
