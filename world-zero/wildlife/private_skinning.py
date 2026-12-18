"""Unregistered Skinning intent boundary; no native item insertion or loot authority."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Protocol
from uuid import UUID

from canonical_drop_evidence_gate import End, Start, inspect_pair
from canonical_drop_outbox import Conflict
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import Species, claim_identity

# Exact historical candidate, not a registration or a new canonical drop row.
SOURCE = Species('F028', 'cobblemon:swinub', ('Articuno',), 'private_skinning_scope', ())
HIDE = 'origins_skin:{key:"cured_hide"}'
SINK = 'frostpine_binding'
SINK_CMD = 423246
HEX = re.compile('[0-9a-f]{64}')


def open_skinning(path: Path):
    raise PermissionError('Skinning has no reviewed native defeat-and-inventory host')


@dataclass(frozen=True)
class Query:
    claim: str
    start: Start
    loot_digest: str


@dataclass(frozen=True)
class ConfirmedDefeat:
    query: Query
    end: End
    authenticated_owner: UUID
    commit_digest: str


class DurableNativeWitness(Protocol):
    def confirmed(self, query: Query) -> ConfirmedDefeat | None:
        """Server-only lookup of persisted, authenticated exact original-specimen defeat.

        Not a callback DTO decoder. Absent, uncertain or in-flight native
        evidence cannot issue a confirmation. No writes in this method.
        """
        ...


@dataclass(frozen=True)
class CureIntent:
    key: str
    claim: str
    owner: UUID
    world: str
    native_commit_digest: str
    hide_tag: str = HIDE
    units: int = 1


class _Skinning(_SpawnLedger):
    """Offline storage harness. Adds a table, never mutates an established loot right."""

    def __init__(self, path: Path, world: str):
        if not isinstance(world, str) or not 1 <= len(world) <= 128:
            raise ValueError('explicit native world authority required')
        self.world = world
        super().__init__(path)
        try:
            with self._txn():
                self.db.execute('''CREATE TABLE IF NOT EXISTS skinning_cure_intents(
                   claim TEXT PRIMARY KEY REFERENCES claims(claim),
                   owner TEXT NOT NULL, intent TEXT NOT NULL UNIQUE,
                   native_commit TEXT NOT NULL UNIQUE, world TEXT NOT NULL,
                   loot_digest TEXT NOT NULL
                )''')
        except BaseException:
            self.close()
            raise

    def _query(self, claim: str, owner: UUID) -> Query:
        if not isinstance(claim, str) or not HEX.fullmatch(claim):
            raise ValueError('invalid managed claim')
        owner_hex = self._uuid(owner)
        row = self.db.execute(
            '''SELECT s.specimen,c.digest,c.payload FROM drop_spawns s
               JOIN claims c ON c.claim=s.staged_claim AND c.recipient=s.participant
               WHERE s.staged_claim=? AND s.participant=? AND s.world=?
                     AND s.realm='Articuno' AND s.family='F028' AND s.species='cobblemon:swinub' ''',
            (claim, owner_hex, self.world)
        ).fetchone()
        if row is None:
            raise PermissionError('no eligible exact managed defeat reserved for this owner')
        specimen, digest, payload = row
        binding, battle, participant, staged = self._read(UUID(hex=specimen))
        if (staged != claim or participant != owner_hex or battle is None
                or binding.world != self.world or not isinstance(payload, bytes)
                or sha256(payload).hexdigest() != digest
                or claim_identity(UUID(hex=battle), binding.specimen) != claim):
            raise Conflict('underlying managed claim is inconsistent')
        return Query(claim, Start(UUID(hex=battle), owner, binding, True), digest)

    def prepare(self, claim: str, owner: UUID, witness: DurableNativeWitness) -> CureIntent:
        """Reserve once; output names an intent, not delivered hide or redeemed loot."""
        # Do not call native evidence provider with foreign or unclaimed identities.
        with self._txn():
            query = self._query(claim, owner)
            if self.db.execute('SELECT 1 FROM skinning_cure_intents WHERE claim=?', (claim,)).fetchone():
                raise Conflict('Skinning processing already reserved for the managed defeat')
        proof = witness.confirmed(query)
        if (type(proof) is not ConfirmedDefeat or proof.query != query or proof.authenticated_owner != owner
                or type(proof.end) is not End or not isinstance(proof.commit_digest, str)
                or not HEX.fullmatch(proof.commit_digest)):
            raise PermissionError('durable authenticated native defeat is unavailable')
        # All native predicates belong to the confirmed evidence, not to request args.
        inspect_pair(query.start, proof.end, query.start.binding, SOURCE, True)
        key = sha256(json.dumps(['origins/private-skinning-cure-intent/v1', self.world,
                                 claim, owner.hex, query.loot_digest, proof.commit_digest, HIDE],
                                separators=(',', ':')).encode()).hexdigest()
        with self._txn():
            if self._query(claim, owner) != query:
                raise Conflict('managed claim changed during confirmation')
            if self.db.execute('SELECT 1 FROM skinning_cure_intents WHERE claim=? OR native_commit=?',
                               (claim, proof.commit_digest)).fetchone():
                raise Conflict('Skinning defeat or native commit was already reserved')
            self.db.execute('INSERT INTO skinning_cure_intents VALUES(?,?,?,?,?,?)',
                            (claim, owner.hex, key, proof.commit_digest, self.world, query.loot_digest))
        return CureIntent(key, claim, owner, self.world, proof.commit_digest)
