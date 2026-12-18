"""Check the exact private Guardian start/end session ABI without loading a game."""
import argparse
from hashlib import file_digest
from pathlib import Path
import subprocess

COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
MINECRAFT='a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96'


def exact(file, pin):
    with file.open('rb') as stream:
        if file_digest(stream,'sha256').hexdigest()!=pin:
            raise ValueError('wrong exact native ABI source')


def verify(cobblemon,minecraft,javap):
    exact(cobblemon,COBBLEMON)
    exact(minecraft,MINECRAFT)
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
        (dump(minecraft,'net.minecraft.class_3222'),('class_3244 field_13987;',)),
        (dump(minecraft,'net.minecraft.class_3244'),('class_3222 method_32311();',)),
        (dump(minecraft,'net.minecraft.class_8609'),('class_2535 field_45013;',)),
        (dump(minecraft,'net.minecraft.class_2535'),('boolean method_10758();',)),
    )
    for text,symbols in checks:
        if any(s not in text for s in symbols):
            raise ValueError('native Guardian session/end contract changed')
    if not end.index('Field ended:Z') < end.index('CobblemonEvents.BATTLE_ENDED:') < end.index('BattleRegistry.closeBattle:'):
        raise ValueError('native Guardian terminal dispatch order changed')
    return sum(len(symbols) for _,symbols in checks)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('cobblemon','minecraft','javap'):p.add_argument('--'+k,type=Path,required=True)
    print(f'{verify(**vars(p.parse_args()))} exact native Guardian session/terminal ABI markers; no game.')
