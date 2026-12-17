"""Read-only live-target data boundary. Never produces permission to damage."""
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import compile_tables


@dataclass(frozen=True)
class NativeIdentity:
    """Facts a future trusted, server-thread read-only PokemonEntity host must verify.

    Not a packet format or proof of player authentication. Spawn/load signals
    are only useful for collecting candidate identities, never sufficient
    authority to mark a managed entity or enroll a player.
    """
    entity: UUID
    specimen: UUID
    world: str
    realm: str
    species: str
    original_entity: bool
    standard_form: bool
    pokemon_owner: UUID | None
    had_trainer: bool
    is_clone: bool
    in_battle: bool


def open_rogue_target_preflight(_path: Path):
    raise PermissionError('no reviewed pre-battle native owner enrollment or ordinary Rogue action host')


class _RogueTargetPreflight:
    def __init__(self, ledger: _SpawnLedger, registry_bytes: bytes):
        self._ledger = ledger
        self._profiles = compile_tables(registry_bytes)

    def inspect(self, actual: NativeIdentity, *, active_world: str, active_realm: str) -> str:
        """Explain why a current exact specimen cannot be used as an ordinary target."""
        if (not isinstance(actual,NativeIdentity) or not isinstance(actual.entity,UUID)
                or not isinstance(actual.specimen,UUID) or not actual.entity.int
                or not actual.specimen.int or actual.entity == actual.specimen
                or actual.original_entity is not True or actual.standard_form is not True):
            return 'unverified_native_entity'
        if actual.in_battle is not False:
            return 'native_battle_active'
        if actual.is_clone is not False or actual.pokemon_owner is not None or actual.had_trainer is not False:
            return 'not_original_unowned_wild'
        if (not isinstance(actual.world,str) or not actual.world or actual.world != active_world
                or actual.realm not in ('Articuno','Zapdos','Moltres') or actual.realm != active_realm):
            return 'inactive_or_foreign_instance'
        entry = self._profiles.get(actual.species) if isinstance(actual.species,str) else None
        if entry is None or entry.design_approval != 'user_approved' or actual.realm not in entry.realms:
            return 'species_not_approved_for_this_realm'
        snapshot = self._ledger.managed_target_snapshot(actual.specimen)
        if snapshot is None:
            return 'not_managed'
        before = snapshot.binding
        if (before.world,before.realm,before.family,before.species) != (
                actual.world,actual.realm,entry.family,entry.native_id):
            return 'binding_does_not_match_live_identity'
        if snapshot.has_staged_claim:
            return 'already_consumed_for_reward'
        if snapshot.battle is not None or snapshot.participant is not None:
            return 'battle_reservation_cannot_enroll_physical_action'
        # Even an exact, live, approved managed specimen has no pre-battle enrollment.
        # Never promote absence of a reservation, a Pokémon's owner, or event actor ID to one.
        return 'prebattle_encounter_owner_missing'
