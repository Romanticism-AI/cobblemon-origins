"""Unregistered admission for the exact signature recipe pilot; no item or effect hooks."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import MappingProxyType
from typing import Protocol
from uuid import UUID

from private_slots import OwnedItem, SignatureEvidence, Refused, _text, PIN, _uuid

WORLD=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORLD/'economy'))
from signature_recipes import compile_recipes  # noqa: E402

# The five actual canonical playable classes. Guardian 6 is deliberately not a registered Alpha class.
LIVE_ROLES={1:'Warrior',2:'Rogue',3:'Hunter',4:'Mage',5:'Priest'}
TYPES=frozenset('Normal Fire Water Electric Grass Ice Fighting Poison Ground Flying Psychic Bug Rock Ghost Dragon Dark Steel Fairy'.split())


@dataclass(frozen=True)
class Bond:
    pokemon: UUID
    owner: UUID
    family: str
    species: str
    standard_root: bool


@dataclass(frozen=True)
class Actor:
    """A settled, authenticated, current read of the issued profile, not client input.

    No snapshot (None) means unavailable. A settled empty Bond/affinity is a
    real revocation only if the owning provider has positively read it.
    """
    account: UUID
    session: UUID
    revision: str
    authenticated: bool
    canonical_class: int
    bond: Bond | None
    elemental_affinity: frozenset
    # Supplied only after the owner's exact species-affinity decision independently succeeds.
    eligible_families: frozenset


class PilotHost(Protocol):
    def current_signature_actor(self, owner: UUID) -> Actor | None: ...
    def confirmed_signature_item_revoked(self, owner: UUID, instance: UUID, item_key: str,
                                         original_identity_evidence: str) -> bool | None: ...


@dataclass(frozen=True)
class Rule:
    item_key: str
    slot_kind: str
    family: str
    species: str
    grade: int
    role: str
    types: frozenset


class Pilot:
    """A conservative verifier on top of existing issued-item and exact account authority."""

    def __init__(self,catalog: bytes,workshop: bytes,runtime: bytes,host: PilotHost):
        if host is None:
            raise Refused('missing pilot authority')
        book=compile_recipes(catalog,workshop,runtime)
        rules={}
        rows={r['id']:r for r in json.loads(catalog)['registry']}
        for key, recipe in book.recipes.items():
            p=recipe.source
            row=rows[p.family]
            t=frozenset(row['types'])
            if not t or not t<=TYPES or row['class'] not in {*LIVE_ROLES.values(),'Guardian'}:
                raise Refused('unknown signature rule')
            rules[key]=Rule(key,p.slot,p.family,'cobblemon:'+p.species,p.grade,row['class'],t)
        self.rules=MappingProxyType(rules)
        self._host=host

    def _read(self,owner):
        """Two agreeing authority reads fence replacement during the observation."""
        first=self._host.current_signature_actor(owner)
        second=self._host.current_signature_actor(owner)
        if (not isinstance(first,Actor) or type(second) is not Actor or first!=second
                or first.account!=owner or first.authenticated is not True or not _text(first.revision,PIN)
                or type(first.canonical_class) is not int
                or type(first.elemental_affinity) is not frozenset or not first.elemental_affinity<=TYPES
                or type(first.eligible_families) is not frozenset
                or any(not _text(family,r'F00[1-9]|F0[1-8][0-9]|F090') for family in first.eligible_families)):
            raise Refused('current settled signature actor state unavailable')
        _uuid(first.session)
        if first.bond is not None:
            if (type(first.bond) is not Bond or type(first.bond.standard_root) is not bool
                    or not _text(first.bond.family,r'F00[1-9]|F0[1-8][0-9]|F090')
                    or not _text(first.bond.species,r'cobblemon:[a-z0-9_]+')):
                raise Refused('malformed signature Bond')
            _uuid(first.bond.pokemon)
            _uuid(first.bond.owner)
        return first

    @staticmethod
    def _eligible(actor,rule):
        b=actor.bond
        return (LIVE_ROLES.get(actor.canonical_class)==rule.role and b is not None
                and b.owner==actor.account and b.standard_root is True
                and (b.family,b.species)==(rule.family,rule.species)
                and rule.family in actor.eligible_families
                and not actor.elemental_affinity.isdisjoint(rule.types))

    def verify(self,item: OwnedItem) -> SignatureEvidence:
        rule=self.rules.get(item.item_key)
        if (rule is None or (item.slot_kind,item.family,item.species)!=(rule.slot_kind,rule.family,rule.species)
                or type(item.grade) is not int or item.grade!=rule.grade):
            raise Refused('unreviewed pilot signature item/grade')
        actor=self._read(item.owner)
        if not self._eligible(actor,rule):
            raise Refused('current Bond, role, or signature affinity not eligible')
        # This is audit provenance, not a credential or a password. Raw native IDs/session are not exposed.
        material='/'.join((item.owner.hex,item.instance.hex,item.item_key,item.identity_evidence,
                           actor.session.hex,actor.revision,actor.bond.pokemon.hex))
        evidence=sha256(('origins/pilot/signature/equip/1\0'+material).encode()).hexdigest()
        return SignatureEvidence(item.owner,item.instance,item.item_key,rule.family,rule.species,evidence)

    def revoked(self,owner: UUID,instance: UUID,item_key: str,identity_evidence: str) -> bool:
        rule=self.rules.get(item_key)
        if rule is None:
            raise Refused('no reviewed pilot signature rule')
        if not _text(identity_evidence,PIN):
            raise Refused('malformed issued provenance')
        custody=getattr(self._host,'confirmed_signature_item_revoked',None)
        if custody is not None and custody(owner,instance,item_key,identity_evidence) is True:
            if custody(owner,instance,item_key,identity_evidence) is True:
                return True
            raise Refused('signature custody changed during revocation')
        return not self._eligible(self._read(owner),rule)
