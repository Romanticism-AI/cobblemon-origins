"""Compile Stage II drop proposals. No item giver, runtime listener or public activation."""
from __future__ import annotations

from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
from pathlib import Path
import re
from uuid import UUID

# Exact reviewed public source and byte-exact sibling export; approval still explicit per row.
PINS = {
    '4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2',
    'fd09e00e2bea16dc2cf96a8f3133c7b3c0fd883bd0a947f215959d6d63f9438d',
}
REALMS = {'Articuno', 'Zapdos', 'Moltres'}
CATEGORIES = {'common_shared', 'common_specific', 'rare_signature'}


@dataclass(frozen=True)
class Drop:
    name: str
    category: str
    chance_percent: int
    units: int


@dataclass(frozen=True)
class Species:
    family: str
    native_id: str
    realms: tuple
    design_approval: str
    drops: tuple


@dataclass(frozen=True)
class Victory:
    """Data to be supplied by a future trusted current-bound native provider, not a credential."""
    battle: UUID
    specimen: UUID
    player: UUID
    native_species: str
    realm: str
    profile: str
    outcome: str
    fainted: bool
    enrolled_winners: int
    eligible_wild: bool


def _unique(values):
    result = {}
    for k, v in values:
        if k in result:
            raise ValueError('duplicate JSON key')
        result[k] = v
    return result


def _validate_drops(drops):
    """One independent common roll and one rare roll, both one unit.
    Also checked at the final pure planner boundary, not only on catalog parse.
    """
    if type(drops) is not tuple or len(drops) != 2:
        raise ValueError('expected one common and one distinctly rarer signature')
    for d in drops:
        if (type(d) is not Drop or type(d.name) is not str
                or not re.fullmatch(r"[A-Za-z][A-Za-z -]{1,50}", d.name)
                or type(d.category) is not str or d.category not in CATEGORIES
                or type(d.chance_percent) is not int or not 0 < d.chance_percent < 100
                or type(d.units) is not int or d.units != 1):
            raise ValueError('unsupported drop row')
    if (sum(d.category == 'rare_signature' for d in drops) != 1
            or len({d.name.casefold() for d in drops}) != 2
            or max(d.chance_percent for d in drops if d.category == 'rare_signature')
            >= min(d.chance_percent for d in drops if d.category != 'rare_signature')):
        raise ValueError('expected one common and one distinctly rarer signature')


def compile_tables(raw: bytes) -> dict[str, Species]:
    if len(raw) > 2_000_000 or sha256(raw).hexdigest() not in PINS:
        raise ValueError('unreviewed Stage II source')
    content = json.loads(raw, object_pairs_hook=_unique)
    rows = content['registry']
    batch = {}
    contracts = {}
    for entry in content['batch']:
        family = entry['id']
        if family in batch:
            raise ValueError('duplicate table')
        parsed = []
        for source in entry['drops']:
            name, category, chance, units = (source[k] for k in ('name', 'category', 'chance_pct', 'units'))
            parsed.append(Drop(name, category, chance, units))
        _validate_drops(tuple(parsed))
        for d in parsed:
            # Name identity is globally case-insensitive, not per category.
            # A shared common may recur only using exact spelling/category;
            # a specific or signature may never adopt another row's label.
            identity=d.name.casefold()
            contract=(d.name,d.category)
            if identity in contracts and (contracts[identity] != contract or d.category != 'common_shared'):
                raise ValueError('conflicting or duplicated item identity')
            contracts[identity]=contract
        batch[family] = tuple(sorted(parsed, key=lambda d: d.category))
    profiles = {}
    families = set()
    for e in rows:
        family, name, realms, state = (e[k] for k in ('id', 'species', 'realms', 'approval'))
        if (not re.fullmatch(r'F[0-9]{3}', family) or not re.fullmatch(r'[A-Za-z]+', name)
                or not realms or set(realms) - REALMS or len(set(realms)) != len(realms)
                or state not in {'user_approved', 'agent_reviewed', 'pending'}):
            raise ValueError('bad Stage II species identity')
        native = 'cobblemon:' + name.lower()
        if native in profiles or family in families:
            raise ValueError('duplicate identity')
        families.add(family)
        profiles[native] = Species(family, native, tuple(realms), state, batch.get(family, ()))
    if not set(batch) <= families or families != {f'F{i:03}' for i in range(1, 91)}:
        raise ValueError('incomplete base-species roster')
    return profiles


def _roll(key: bytes, identity: bytes, category: str) -> int:
    # Rejection prevents modulo bias; category domain separation keeps rare independent.
    modulus = 100
    limit = (1 << 32) // modulus * modulus
    for counter in range(256):
        value = int.from_bytes(hmac.digest(key, identity + category.encode('ascii') + bytes([counter]), 'sha256')[:4],
                               'big')
        if value < limit:
            return value % modulus
    raise RuntimeError('roll did not converge')


def _claim_input(battle: UUID, specimen: UUID) -> bytes:
    """The planner's canonical claim domain, not a spawn binding."""
    return b'ORIGINS/stage-ii/drop-plan/v1\0' + battle.bytes + specimen.bytes


def claim_identity(battle: UUID, specimen: UUID) -> str:
    return sha256(_claim_input(battle, specimen)).hexdigest()


def _plan(victory: Victory, table: Species, world_salt: bytes) -> tuple[str, tuple[Drop, ...]]:
    """Dry-run only. Does not verify native evidence and cannot award any item."""
    ids = (victory.battle, victory.specimen, victory.player)
    if (not isinstance(world_salt, bytes) or len(world_salt) < 32
            or any(not isinstance(value, UUID) or value.int == 0 for value in ids) or len(set(ids)) != 3):
        raise ValueError('missing stable identities or world salt')
    if (victory.native_species != table.native_id or victory.realm not in table.realms
            or victory.profile != table.family or victory.outcome != 'native_victory'
            or victory.fainted is not True or victory.eligible_wild is not True
            or type(victory.enrolled_winners) is not int or victory.enrolled_winners != 1
            or not table.drops):
        raise ValueError('ineligible dry-run evidence')
    _validate_drops(table.drops)
    identity = _claim_input(victory.battle, victory.specimen)
    # The roll excludes player, realm and other mutable fields, so retries or
    # transfer cannot reroll. The future host must persist this key atomically
    # with its recipient binding, once per real defeated specimen and battle.
    claim = claim_identity(victory.battle, victory.specimen)
    return claim, tuple(d for d in table.drops if _roll(world_salt, identity, d.category) < d.chance_percent)


def report(profiles: dict[str, Species]) -> dict:
    data = []
    for p in sorted(profiles.values(), key=lambda x: x.family):
        state = 'proposal_rates_not_live_approved' if p.drops else 'explicit_table_missing'
        data.append({'family': p.family, 'species': p.native_id, 'realms': list(p.realms),
                     'design_approval': p.design_approval, 'state': state,
                     'proposed_rows': [dict(name=d.name, category=d.category, chance_pct=d.chance_percent,
                                             units=d.units) for d in p.drops]})
    return {'schema': 'origins/stage-ii/drop-coverage/1', 'award_emission': False,
            'runtime_enabled': False, 'verified_native_battles': 0, 'rows': data}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', required=True, type=Path)
    a = parser.parse_args()
    with a.catalog.open('rb') as f:
        tables = compile_tables(f.read(2_000_001))
    print(json.dumps(report(tables), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
