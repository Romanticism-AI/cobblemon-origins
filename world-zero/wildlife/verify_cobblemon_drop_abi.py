"""Verify drops can observe native local pinned Cobblemon events; no launch or registration."""
import argparse
from pathlib import Path
import subprocess

PIN = '77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
PREFIX = 'com.cobblemon.mod.common.'
SIGNATURES = {
    'api.events.CobblemonEvents': ('BATTLE_STARTED_POST;', 'BATTLE_ENDED;', 'POKEMON_CAPTURED;'),
    'api.events.battles.BattleStartedEvent$Post': ('getBattle();',),
    'api.events.battles.BattleEndedEvent': ('getBattle();', 'getResult();', 'isPvW();', 'getWasCapture();',
                                          'getWasForfeit();', 'getWasFled();', 'getWasStopped();'),
    'api.battles.model.BattleEndResult': ('VICTORY;', 'CAPTURE;', 'FORFEIT;', 'FLED;', 'STOPPED;'),
    'api.battles.model.PokemonBattle': ('isPvW();','getBattleId();','getActors();','getWinners();','getLosers();'),
    'api.battles.model.actor.BattleActor': ('getUuid();', 'getPokemonList();'),
    'battles.actor.PlayerBattleActor': ('class_3222 getEntity();','getPlayerUUIDs();'),
    'battles.actor.PokemonBattleActor': ('PokemonEntity getEntity();', 'getPokemon();'),
    'battles.pokemon.BattlePokemon': ('getOriginalPokemon();', 'getUuid();', 'getHealth();',
                                      'getFacedOpponents();', 'getFaintedAt();'),
    'pokemon.Pokemon': ('getUuid();','getOwnerUUID();','getOriginalTrainerType();','getSpecies();','getForm();'),
    'pokemon.Species': ('getResourceIdentifier();','getStandardForm();'),
    'entity.pokemon.PokemonEntity': ('isBattleClone();','getPokemon();'),
    'api.events.pokemon.PokemonCapturedEvent': ('getPokemon();', 'getPlayer();', 'getPokeBallEntity();'),
    'entity.pokeball.EmptyPokeBallEntity': ('PlayerPartyStore.add:', 'CobblemonEvents.POKEMON_CAPTURED:'),
    'api.reactive.SimpleObservable': ('subscribe(java.util.function.Consumer<T>);','unsubscribe('),
}


def verify(jar, javap):
    with jar.open('rb') as stream:
        from hashlib import file_digest
        if file_digest(stream,'sha256').hexdigest() != PIN:
            raise ValueError('unsupported Cobblemon jar')
    hits = 0
    for name, tokens in SIGNATURES.items():
        output = subprocess.check_output([javap,'-p','-c','-classpath',str(jar),PREFIX+name],
                                         text=True,timeout=20)
        if name == 'api.battles.model.PokemonBattle':
            # These are findings from bytecode, not API guarantees across versions.
            ctor = output.split('java.util.UUID getBattleId();',1)[0]
            ending = output.split('public final void end();',1)[1].split('public final void sendUpdate',1)[0]
            if ('java/util/UUID.randomUUID:' not in ctor or 'Field battleId:Ljava/util/UUID;' not in ctor
                    or 'CobblemonEvents.BATTLE_ENDED:' not in ending
                    or 'BattleEndedEvent."<init>":' not in ending):
                raise ValueError('unexpected native battle identity or end event')
            hits += 4
        if name == 'battles.pokemon.BattlePokemon':
            uuid = output.split('java.util.UUID getUuid();',1)[1].split('public final int getHealth();',1)[0]
            if 'Field effectedPokemon:' not in uuid or 'Pokemon.getUuid:' not in uuid:
                raise ValueError('unexpected effective Pokémon identity')
            hits += 2
        if name == 'entity.pokeball.EmptyPokeBallEntity':
            write, _ = output.split('PlayerPartyStore.add:', 1)[1].split('CobblemonEvents.POKEMON_CAPTURED:', 1)
            if not write.splitlines()[1].strip().endswith(': pop'):
                raise ValueError('capture storage result is no longer discarded by pinned native flow')
            hits += 1
        if missing := [token for token in tokens if token not in output]:
            raise ValueError(f'{name}: missing {missing}')
        hits += len(tokens)
    return hits


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('jar',type=Path)
    cli.add_argument('--javap',default='javap')
    args = cli.parse_args()
    result = verify(args.jar,args.javap)
    print(f'Exact offline check: {len(SIGNATURES)} Cobblemon classes, {result} markers; no runtime or player.')
