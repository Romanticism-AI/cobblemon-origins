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


def inspect_pair(start: Start | None, end: End, current: Binding | None,
                 profile: Species, won_in_current_instance: bool) -> Binding:
    """Validate comparison only. A caller must obtain every argument from trusted server state."""
    fail = ValueError('missing reviewed current native encounter evidence')
    if start is None or current is None or current != start.binding:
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
