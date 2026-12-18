"""Bind exact Whiteout & stock NPC evidence without synthesizing a combined fight."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
import subprocess

from stage_private_five_fields_fabric import exact, need
from whiteout_guardian_spawn_smoke import preflight, SPECIES, SEAT, CENTER

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT/'wildlife/native/npc_battle_qa/Native-Stock-NPC-Negative-25589.json'
WHITEOUT = ROOT/'qa/gameplay/evidence/Whiteout-Proposed-Sneasel-Native-V2.json'
NPC_SHA = '549a39a56fbe1085a2dae75eb6c0c6f6db104f030d1437207b9e8295718b556e'
WHITEOUT_SHA = 'c68319e42a775882eb8af18f25e81b215c87119b945bb44186616790eff49e4c'
COBBLEMON = '77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
NATIVE = 'com.cobblemon.mod.common.'
JAR = 'mods/Cobblemon-fabric-1.8.4+1.21.1.jar'


def method(output, signature):
    pieces=output.split(signature+';',1)
    need(len(pieces)==2,f'missing exact native method: {signature}')
    return re.split(r'\n  (?:public|private|protected) ',pieces[1],maxsplit=1)[0]


def abi(jar,javap):
    exact(jar,COBBLEMON)
    def check(name):
        return subprocess.check_output([str(javap),'-c','-p','-classpath',str(jar),NATIVE+name],
                                       text=True,timeout=20)
    entity=check('entity.pokemon.PokemonEntity')
    admission=method(entity,'boolean canBattle(net.minecraft.class_1657)')
    player_path=method(entity,'boolean forceBattle(net.minecraft.class_3222)')
    wild=check('battles.actor.PokemonBattleActor')
    npc=check('entity.npc.NPCBattleActor')
    builder=check('battles.BattleBuilder')
    for text,tokens in (
        (admission,('String player','checkNotNullParameter','isPartyBusy','Field UNBATTLEABLE','isBusy:','getBattleId:')),
        (player_path,('Method canBattle:(Lnet/minecraft/class_1657;)Z','PlayerExtensionsKt.party:',
                      'BattleBuilder.pve')),
        (wild,('Field com/cobblemon/mod/common/api/battles/model/actor/ActorType.WILD:',
               'BattlePokemon.getEntity:', 'BattlePokemon.getEffectedPokemon:')),
        (npc,('Field com/cobblemon/mod/common/api/battles/model/actor/ActorType.NPC:',
              'entity.npc.NPCEntity', 'api.storage.party.PartyStore')),
        (builder,('class com/cobblemon/mod/common/battles/actor/PokemonBattleActor',
                  'PokemonEntity.getPokemon:', 'PlayerBattleActor')),
    ):
        need(all(token in text for token in tokens),'pinned native actor/admission assumptions changed')


def evidence(meta, prior, npc):
    need(prior['seat']==meta['seat']==SEAT
         and prior['species']==meta['species']=='cobblemon:'+SPECIES
         and prior['sourceStage']==meta['sourceStage'] and prior['finalGeometry']==meta['finalGeometry']
         and prior['finalRegion']==meta['finalRegion'] and prior['canonicalPacks']==meta['canonicalPacks']==18
         and prior['result']['position']==list(CENTER) and prior['result']['nativeOwnerFieldsAbsent'] is True
         and prior['result']['uncatchable'] is True and prior['result']['battling'] is False
         and prior['result']['temporaryTicketsReleased'] is True
         and prior['result']['outputItems']==prior['result']['outputXPOrbs']==0
         and prior['zeroPlayers'] is True and prior['cleanStop'] is True and prior['battle'] is False
         and prior['specimenIsApproved'] is False and prior['alphaMechanicProven'] is False
         and prior['reward'] is False and prior['temporaryWorldDeleted'] is True,
         'signed seat or native proposal closure failed')
    need(npc['registeredNativeNPCs']==2 and npc['playerActors']==0
         and npc['nativePvW'] is False and npc['nativeVictoryEvents']==npc['nativeEndEvents']==1
         and npc['scopedNativeStockChoiceBarrier'] is True and npc['stockChoiceCallbacks']==2
         and npc['nativeMoves']>0 and npc['nativeDamageEvents']>0 and npc['nativeFaints']>0
         and npc['dropObserverAccepted']==npc['dropObserverHostLookups']==0
         and npc['allDimensionsSaved'] is True and npc['eulaRemoved'] is True
         and npc['guardianOrAlphaBattleVerified'] is False and npc['rewardsVerified'] is False,
         'stock NPC closure is not exact zero-player negative proof')
    return {'decision':'DENIED_NO_PLAYER_NATIVE_WILD_ENTRY','registeredOrBooted':False,
            'stockBarrierAllowedForExactWhiteoutEntity':False,'combinedNativeBattleVerified':False,
            'alphaOrPlayerPayoutVerified':False,'seat':SEAT,'nativeSpecimen':'cobblemon:'+SPECIES,
            'nativeStockSeatActor':'WILD','provenQueueActors':['NPC','NPC'],
            'requiredNativeFirstActor':'authorized current native player with eligible party',
            'priorClosure':{'proposedSeatSmoke':WHITEOUT_SHA,'stockNpcEngine':NPC_SHA},
            'unchangedReviewedCanonicalPacks':meta['canonicalPacks'],
            'redecodedSignedBlocks':meta['checkedHistoricalBlocks'],'cobblemon':COBBLEMON}


def inspect(stage,cache,seat,javap,*,prior_path=WHITEOUT,npc_path=NPC):
    prior=json.loads(exact(prior_path,WHITEOUT_SHA))
    npc=json.loads(exact(npc_path,NPC_SHA))
    _,_,_,meta=preflight(stage,cache,seat)
    abi(stage/JAR,javap)
    return evidence(meta,prior,npc)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('stage','cache','seat','javap'): p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(inspect(a.stage,a.cache,a.seat,a.javap),indent=2,sort_keys=True))
