"""Check the exact private Guardian start/end session ABI without loading a game."""
import argparse
import re
from hashlib import file_digest
from pathlib import Path
import subprocess

COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
MINECRAFT='a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96'
REBUILT_MINECRAFT='0f3c3c3e480479030d330fb166f49516e7fd9957ab19e7ca090230abc666140f'


def exact(file, pin):
    with file.open('rb') as stream:
        if file_digest(stream,'sha256').hexdigest()!=pin:
            raise ValueError('wrong exact native ABI source')


def verify(cobblemon,minecraft,javap):
    exact(cobblemon,COBBLEMON)
    try:
        exact(minecraft,MINECRAFT)
    except ValueError:
        exact(minecraft,REBUILT_MINECRAFT)
    def dump(jar, cls):
        return subprocess.check_output([str(javap),'-p','-c','-classpath',str(jar),cls],text=True,timeout=20)
    pkg='com.cobblemon.mod.common.'
    player_actor=dump(cobblemon,pkg+'battles.actor.PlayerBattleActor')
    lookup=player_actor.split('net.minecraft.class_3222 getEntity();',1)[1].split('getBattleTheme();',1)[0]
    battle=dump(cobblemon,pkg+'api.battles.model.PokemonBattle')
    end=battle.split('public final void end();',1)[1].split('public final void sendUpdate',1)[0]
    event=dump(cobblemon,pkg+'api.events.battles.BattleEndedEvent')
    start=dump(cobblemon,pkg+'api.events.battles.BattleStartedEvent$Post')
    registry=dump(cobblemon,pkg+'battles.BattleRegistry')
    entity=dump(cobblemon,pkg+'entity.pokemon.PokemonEntity')
    battle_mon=dump(cobblemon,pkg+'battles.pokemon.BattlePokemon')
    observable=dump(cobblemon,pkg+'api.reactive.Observable')
    subscription=dump(cobblemon,pkg+'api.reactive.ObservableSubscription')
    reactive=dump(cobblemon,pkg+'api.reactive.SimpleObservable')
    stored_mon=dump(cobblemon,pkg+'pokemon.Pokemon')
    store_reference=dump(cobblemon,pkg+'api.reactive.SettableObservable')
    registry_start=registry.split('public static final com.cobblemon.mod.common.battles.BattleStartResult startBattle(',1)[1].split('startBattle$default(',1)[0]
    registry_put=registry.split('private static final kotlin.Unit startBattle$lambda$0(',1)[1].split('private static final',1)[0]
    adapter=observable.split('private static kotlin.Unit subscribe$lambda$0(',1)[1].split('private static',1)[0]
    closure=subscription.split('public final void handle(',1)[1].split('public final void unsubscribe',1)[0]
    emit=reactive.split('public void emit(',1)[1].split('public com.cobblemon.mod.common.api.reactive.ObservableSubscription',1)[0]
    def bci(text,offset,operand):
        if not re.search(r'^\s*'+str(offset)+r':[^\n]*'+re.escape(operand),text,re.MULTILINE):
            raise ValueError(f'Guardian callback position differs: {offset} {operand}')
    win=dump(cobblemon,pkg+'battles.interpreter.instructions.WinInstruction')
    win_publish=win.split('private static final kotlin.Unit invoke$lambda$12(',1)[1].split('private static',1)[0]
    bci(win_publish,57,'EventObservable.emit:([Ljava/lang/Object;)V')
    if not ('PokemonBattle.end:()V' in win_publish and 'CobblemonEvents.BATTLE_VICTORY:' in win_publish
            and win_publish.index('PokemonBattle.end:()V')<win_publish.index('CobblemonEvents.BATTLE_VICTORY:')):
        raise ValueError('Guardian victory no longer follows native end')
    bci(registry_start,261,'EventObservable.emit:([Ljava/lang/Object;)V')
    bci(end,2611,'EventObservable.emit:([Ljava/lang/Object;)V')
    bci(adapter,2,'Consumer.accept:(Ljava/lang/Object;)V')
    bci(closure,5,'Function1.invoke:(Ljava/lang/Object;)Ljava/lang/Object;')
    bci(emit,112,'ObservableSubscription.handle:(Ljava/lang/Object;)V')
    if not ('BATTLE_STARTED_POST:' in registry_start
            and registry_start.index('Function0.invoke:')<registry_start.index('BATTLE_STARTED_POST:')
            and 'Map.put:' in registry_put and 'startShowdown:' in registry_put
            and registry_put.index('Map.put:')<registry_put.index('startShowdown:')):
        raise ValueError('Guardian start no longer registers the exact native battle before POST')
    checks=(
        (lookup,('getUuid:', 'PlayerExtensionsKt.getPlayer:(Ljava/util/UUID;)Lnet/minecraft/class_3222;')),
        (battle,('boolean getEnded();','boolean isPvW();','getWinners();','getLosers();')),
        (end,('Field ended:Z','CobblemonEvents.BATTLE_ENDED:','BattleRegistry.closeBattle:')),
        (event,('getBattle();','getWasVictory();','getWasCapture();','getWasForfeit();','getWasFled();',
                'getWasStopped();','getForfeitedBy();')),
        (start,('getBattle();',)),
        (registry,('public static final com.cobblemon.mod.common.api.battles.model.PokemonBattle getBattle(java.util.UUID);',)),
        (entity,('Pokemon getPokemon();', 'boolean isUncatchable();', 'boolean isBattleClone();')),
        (battle_mon,('getOriginalPokemon();','getFaintedAt();','getHealth();','getFacedOpponents();')),
        (stored_mon,('getOriginalTrainer();','getOriginalTrainerType();','getStoreCoordinates();','isBattleClone();')),
        (store_reference,(' get();',)),
        (dump(minecraft,'net.minecraft.class_3222'),('class_3244 field_13987;','class_7822 method_45163();')),
        (dump(minecraft,'net.minecraft.class_7822'),('boolean method_51466();','java.util.UUID comp_1085();')),
        (dump(minecraft,'net.minecraft.class_3218'),('method_14190(java.util.UUID);','method_8503();')),
        (dump(minecraft,'net.minecraft.server.MinecraftServer'),('boolean method_3860();','method_3760();')),
        (dump(minecraft,'net.minecraft.class_3324'),('method_14602(java.util.UUID);',)),
        (dump(minecraft,'net.minecraft.class_3244'),('class_3222 method_32311();',)),
        (dump(minecraft,'net.minecraft.class_8609'),('class_2535 field_45013;',)),
        (dump(minecraft,'net.minecraft.class_2535'),('boolean method_10758();',)),
    )
    for text,symbols in checks:
        if any(s not in text for s in symbols):
            raise ValueError('native Guardian session/end contract changed')
    if not end.index('Field ended:Z') < end.index('CobblemonEvents.BATTLE_ENDED:') < end.index('BattleRegistry.closeBattle:'):
        raise ValueError('native Guardian terminal dispatch order changed')
    return 8+sum(len(symbols) for _,symbols in checks)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('cobblemon','minecraft','javap'):p.add_argument('--'+k,type=Path,required=True)
    print(f'{verify(**vars(p.parse_args()))} exact native Guardian session/terminal ABI markers; no game.')
