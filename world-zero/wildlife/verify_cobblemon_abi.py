"""Offline verification of exact Cobblemon ABI used by GuardianEvidence. No mod boot."""
import argparse, hashlib, subprocess
from pathlib import Path

PIN = '77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
PREFIX = 'com.cobblemon.mod.common.'
MEMBERS = {
    'api.events.CobblemonEvents': ['BATTLE_STARTED_POST;', 'BATTLE_ENDED;'],
    'api.events.battles.BattleStartedEvent$Post': ['getBattle();'],
    'api.events.battles.BattleEndedEvent': ['getBattle();', 'getResult();'],
    'api.battles.model.BattleEndResult': ['VICTORY;'],
    'api.battles.model.PokemonBattle': ['isPvW();','getBattleId();','getActors();','getWinners();','getLosers();'],
    'api.battles.model.actor.BattleActor': ['getUuid();','getPokemonList();'],
    'battles.actor.PokemonBattleActor': ['getPokemon();','PokemonEntity getEntity();'],
    'battles.actor.PlayerBattleActor': ['extends '+PREFIX+'api.battles.model.actor.BattleActor'],
    'battles.pokemon.BattlePokemon': ['getOriginalPokemon();','getUuid();','getHealth();','getFacedOpponents();','getFaintedAt();'],
    'pokemon.Pokemon': ['getOwnerUUID();','getOriginalTrainerType();'],
    'pokemon.OriginalTrainerType': ['NONE;'],
    'entity.pokemon.PokemonEntity': ['isUncatchable();','isBattleClone();','getBattleId();','String BattleId','method_5667:()Ljava/util/UUID;'],
    'api.reactive.SimpleObservable': ['subscribe(java.util.function.Consumer<T>);','unsubscribe('+PREFIX+'api.reactive.ObservableSubscription<T>);'],
}
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('jar',type=Path)
p.add_argument('--javap',default='javap')
a=p.parse_args()
if hashlib.sha256(a.jar.read_bytes()).hexdigest() != PIN: raise SystemExit('unsupported Cobblemon jar')
for klass, members in MEMBERS.items():
    result=subprocess.check_output([a.javap,'-p','-c','-classpath',str(a.jar),PREFIX+klass],text=True)
    missing=[m for m in members if m not in result]
    if missing: raise SystemExit(f'{klass}: {missing}')
print(f'Pinned Cobblemon ABI: {len(MEMBERS)} classes, {sum(map(len,MEMBERS.values()))} declarations/references; no boot.')
