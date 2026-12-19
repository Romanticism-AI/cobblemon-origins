"""Fail-closed shape check for future server-owned wild-drop evidence. No registration."""
from dataclasses import dataclass
from uuid import UUID

from canonical_drop_tables import Species


@dataclass(frozen=True)
class Binding:
    # Opaque, durable, server-owned spawn binding; not derived from Cobblemon battle UUID.
    encounter: UUID
    specimen: UUID   # original Pokémon UUID, not BattlePokemon.getUuid()
    world: str
    realm: str
    family: str
    species: str
    base_form: bool


@dataclass(frozen=True)
class Start:
    battle: UUID
    participant: UUID
    binding: Binding
    pvw: bool


@dataclass(frozen=True)
class End:
    battle: UUID
    participant: UUID
    original_specimen: UUID
    winner_count: int
    loser_count: int
    result: str
    pvw: bool
    exact_faint: bool
    wild_unowned_original: bool
    faced: bool


@dataclass(frozen=True)
class RetainedWildEnd:
    """Trusted observation: the same original survives a final, unpaid PvW result.

    The future native observer must resolve the original still-loaded entity
    and its current battle ownership after an authoritative end event. A
    disconnect, time limit, server restart, capture or missing entity is not
    sufficient. This record is not a network input or an assertion by the player.
    """
    battle: UUID
    participant: UUID
    original_specimen: UUID
    world: str
    outcome: str
    pvw: bool
    original_alive_unowned_base: bool
    native_battle_ended: bool
    original_not_in_battle: bool


def inspect_unpaid_end(start: Start, end: RetainedWildEnd, current: Binding) -> None:
    if (type(start) is not Start or type(end) is not RetainedWildEnd or type(current) is not Binding
            or start.binding != current or current.base_form is not True
            or (end.battle,end.participant,end.original_specimen,end.world) !=
               (start.battle,start.participant,current.specimen,current.world)
            or end.outcome not in ('PLAYER_WITHDREW','PLAYER_DEFEATED')
            or any(v is not True for v in (start.pvw,end.pvw,end.original_alive_unowned_base,
                                            end.native_battle_ended,end.original_not_in_battle))):
        raise ValueError('missing reviewed final unpaid native encounter evidence')


def inspect_pair(start: Start | None, end: End, current: Binding | None,
                 profile: Species, won_in_current_instance: bool) -> Binding:
    """Validate comparison only. A caller must obtain every argument from trusted server state."""
    fail = ValueError('missing reviewed current native encounter evidence')
    if type(start) is not Start or type(end) is not End or type(current) is not Binding or current != start.binding:
        raise fail
    identities = (start.battle,start.participant,current.specimen,current.encounter)
    if (any(not isinstance(x,UUID) or x.int == 0 for x in identities) or len(set(identities)) != 4
            or not current.world or current.base_form is not True
            or current.realm not in profile.realms or current.family != profile.family
            or current.species != profile.native_id):
        raise fail
    if ((end.battle,end.participant,end.original_specimen) !=
            (start.battle,start.participant,current.specimen)
            or type(end.winner_count) is not int or end.winner_count != 1
            or type(end.loser_count) is not int or end.loser_count != 1
            or end.result != 'VICTORY'
            or any(x is not True for x in (start.pvw,end.pvw,end.exact_faint,end.wild_unowned_original,
                                           end.faced,won_in_current_instance))):
        raise fail
    return current
