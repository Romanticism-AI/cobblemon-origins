"""Verify the two authoritative Cobblemon terminal events without loading Minecraft."""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import subprocess

from verify_guardian_session_abi import COBBLEMON


def ordered(text,*values):
    cursor=0
    for value in values:
        position=text.find(value,cursor)
        if position<0:
            raise ValueError('pinned native terminal marker absent or reordered: '+value)
        cursor=position+len(value)


def verify(jar,java):
    with jar.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=COBBLEMON:raise ValueError('wrong Cobblemon version')
    prefix='com.cobblemon.mod.common.'
    def dump(cls):
        return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                                        '-classpath',str(jar),prefix+cls],text=True,timeout=20)
    win=dump('battles.interpreter.instructions.WinInstruction')
    ins=win.split('kotlin.Unit invoke$lambda$12(',1)[1]
    ordered(ins,'PokemonBattle.setWinners:','PokemonBattle.setLosers:','PokemonBattle.end:',
            'CobblemonEvents.BATTLE_VICTORY:','BattleVictoryEvent."<init>"','EventObservable.emit:')
    battle=dump('api.battles.model.PokemonBattle')
    end=battle.split('public final void end();',1)[1].split('public final void sendUpdate',1)[0]
    ordered(end,'Field ended:Z','CobblemonEvents.BATTLE_ENDED:','BattleEndedEvent."<init>"',
            'EventObservable.emit:','BattleRegistry.closeBattle:')
    registry=dump('battles.BattleRegistry')
    close=registry.split('public static final void closeBattle(',1)[1].split('PokemonBattle getBattle(',1)[0]
    ordered(close,'PokemonBattle.getOnEndHandlers:','Function1.invoke:','Field battleMap:','PokemonBattle.getBattleId:','ConcurrentHashMap.remove:')
    victory=dump('api.events.battles.BattleVictoryEvent')
    for getter in ('getBattle();','getWinners();','getLosers();','boolean getWasWildCapture();'):
        if getter not in victory:raise ValueError('wrong VictoryEvent ABI: '+getter)
    opponent=dump('battles.pokemon.BattlePokemon')
    for reader in ('getOriginalPokemon();','public final int getHealth();','java.lang.Integer getFaintedAt();'):
        if reader not in opponent:raise ValueError('wrong exact opponent reader: '+reader)
    return 'Exact 1.8.4: END while registered → original native on-end handlers → close registry → VICTORY; opponent identity/health/faint ABI verified.'


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--cobblemon',type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args();print(verify(a.cobblemon,a.java))
