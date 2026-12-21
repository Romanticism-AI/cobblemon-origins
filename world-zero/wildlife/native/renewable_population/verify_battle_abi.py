"""Offline proof of released native battle POST registration and terminal emit path."""
from pathlib import Path
from hashlib import sha256
import re,subprocess,sys,json
PIN='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
def verify(jar):
 if sha256(jar.read_bytes()).hexdigest()!=PIN:raise ValueError('unreviewed native release')
 def dump(name):return subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(jar),name],text=True)
 registry=dump('com.cobblemon.mod.common.battles.BattleRegistry')
 start=registry[registry.index('public static final com.cobblemon.mod.common.battles.BattleStartResult startBattle('):registry.index('public static com.cobblemon.mod.common.battles.BattleStartResult startBattle$default')]
 part=start[start.index('202:'):start.index('264:')]
 if not (part.index('Function0.invoke:')<part.index('BATTLE_STARTED_POST')<part.index('BattleStartedEvent$Post."<init>"')<part.index('EventObservable.emit:')):raise ValueError('native post event order changed')
 register=registry[registry.index('private static final kotlin.Unit startBattle$lambda$0'):registry.index('private static final kotlin.Unit tick$lambda$0')]
 if not register.index('Map.put:')<register.index('startShowdown:'):raise ValueError('native registration order changed')
 battle=dump('com.cobblemon.mod.common.api.battles.model.PokemonBattle')
 end=battle[battle.index('public final void end();'):] if 'public final void end();' in battle else battle[battle.index('public void end();'):]
 if 'BATTLE_ENDED' not in end or 'EventObservable.emit:' not in end:raise ValueError('actual terminal event emitter absent')
 emit=end.index('EventObservable.emit:',end.index('BATTLE_ENDED'))
 if emit>=end.index('BattleRegistry.closeBattle:'):raise ValueError('released end/registry cleanup ordering changed')
 return dict(jar=PIN,registryRegistrationBeforePost=True,postNativeEmissionAfterAcceptedStart=True,actualBattleEndEmitter=True,terminalBeforeNativeRegistryClose=True,live=False)
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1])),indent=2))
