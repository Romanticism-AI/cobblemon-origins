"""Private encounter storage and atomic drop staging. No callback or runtime registration."""
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID, uuid4

from canonical_drop_evidence_gate import Binding, End, Start, inspect_pair
from canonical_drop_outbox import Conflict, Plan, _Outbox
from canonical_drop_tables import Species, claim_identity


@dataclass(frozen=True)
class ManagedTargetSnapshot:
    binding: Binding
    battle: UUID | None
    participant: UUID | None
    has_staged_claim: bool


def open_spawn_ledger(path: Path):
    raise PermissionError('managed wild-drop staging has no reviewed native host')


class _SpawnLedger(_Outbox):
    """Trusted server-only primitive; every observation must be authenticated by its future host."""

    def __init__(self, path: Path):
        super().__init__(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('''CREATE TABLE IF NOT EXISTS drop_spawns(
           encounter TEXT PRIMARY KEY, specimen TEXT NOT NULL UNIQUE,
           world TEXT NOT NULL, realm TEXT NOT NULL, family TEXT NOT NULL,
           species TEXT NOT NULL,
           battle TEXT UNIQUE, participant TEXT, staged_claim TEXT UNIQUE REFERENCES claims(claim),
           CHECK ((battle IS NULL)=(participant IS NULL)),
           CHECK (staged_claim IS NULL OR battle IS NOT NULL)
        )''')

    def stage(self, plan: Plan) -> str:
        # The generic offline outbox API cannot mint managed wild claims.
        raise Conflict('managed staging requires exact native reservation consumption')

    def _pending_in_transaction(self, now: int):
        return self.db.execute(
            """SELECT c.claim,c.payload,c.digest FROM claims c
               JOIN drop_spawns s ON s.staged_claim=c.claim AND s.participant=c.recipient
               WHERE c.state='pending' AND (c.lease_until IS NULL OR c.lease_until<=?)
               ORDER BY c.rowid LIMIT 1""",(now,)).fetchone()

    def _allow_ack_in_transaction(self, receipt) -> bool:
        return self.db.execute(
            'SELECT 1 FROM drop_spawns WHERE staged_claim=? AND participant=?',
            (receipt.claim,receipt.recipient.hex)).fetchone() is not None

    @staticmethod
    def _uuid(x):
        if not isinstance(x, UUID) or x.int == 0:
            raise ValueError('missing valid native UUID')
        return x.hex

    def _read(self, specimen):
        row = self.db.execute(
            '''SELECT encounter,specimen,world,realm,family,species,battle,participant,staged_claim
               FROM drop_spawns WHERE specimen=?''',(self._uuid(specimen),)).fetchone()
        if row is None:
            raise Conflict('no managed spawn binding for original specimen')
        encounter, original, world, realm, family, name, battle, player, staged = row
        return Binding(UUID(hex=encounter),UUID(hex=original),world,realm,family,name,True),battle,player,staged

    def managed_target_snapshot(self, specimen: UUID) -> ManagedTargetSnapshot | None:
        """Read only; a drop reservation names a battle participant, not a physical-action owner."""
        specimen_key = self._uuid(specimen)
        try:
            binding,battle,participant,claim = self._read(specimen)
        except Conflict:
            return None
        if binding.specimen.hex != specimen_key:
            raise Conflict('managed specimen key mismatch')
        return ManagedTargetSnapshot(binding, UUID(hex=battle) if battle else None,
                                     UUID(hex=participant) if participant else None, claim is not None)

    def assign(self, specimen: UUID, world: str, realm: str, profile: Species,
               *, base_wild_original: bool) -> Binding:
        """Assign an encounter only for a newly created server-managed wild base specimen."""
        original = self._uuid(specimen)
        if (base_wild_original is not True or not isinstance(world,str) or not 1<=len(world)<=128
                or realm not in profile.realms):
            raise ValueError('unreviewed managed spawn')
        fields = (world,realm,profile.family,profile.native_id)
        with self._txn():
            existing = self.db.execute('SELECT 1 FROM drop_spawns WHERE specimen=?',(original,)).fetchone()
            if existing:
                old, *_ = self._read(specimen)
                if fields != (old.world,old.realm,old.family,old.species):
                    raise Conflict('managed specimen cannot be rebound')
                return old
            encounter = uuid4()
            self.db.execute('INSERT INTO drop_spawns VALUES(?,?,?,?,?,?,NULL,NULL,NULL)',
                            (encounter.hex,original,*fields))
            return Binding(encounter,specimen,*fields,True)

    def reserve(self, start: Start) -> bool:
        battle, participant = self._uuid(start.battle), self._uuid(start.participant)
        with self._txn():
            current, held_battle, held_player, done = self._read(start.binding.specimen)
            if current != start.binding or start.pvw is not True or len({
                battle,participant,current.specimen.hex,current.encounter.hex}) != 4:
                raise Conflict('managed start does not match durable binding')
            if held_battle is not None:
                if (battle,participant) != (held_battle,held_player):
                    raise Conflict('encounter already reserved; no change of battle or participant permitted')
                return False
            if done or self.db.execute('SELECT 1 FROM drop_spawns WHERE battle=?',(battle,)).fetchone():
                raise Conflict('battle already bound to a managed encounter')
            self.db.execute('UPDATE drop_spawns SET battle=?,participant=? WHERE encounter=?',
                            (battle,participant,current.encounter.hex))
        return True

    def consume(self, start: Start, end: End, profile: Species, plan: Plan,
                *, won_in_current_instance: bool) -> str:
        """Consume verified current native binding and stage exact host-approved plan together."""
        with self._txn():
            current, battle, participant, staged = self._read(start.binding.specimen)
            inspect_pair(start,end,current,profile,won_in_current_instance)
            if ((battle,participant) != (start.battle.hex,start.participant.hex)
                    or plan.claim != claim_identity(start.battle,current.specimen)
                    or plan.recipient != start.participant
                    or (staged is not None and staged != plan.claim)):
                raise Conflict('result does not match reserved native route and claim')
            exists = self.db.execute('SELECT 1 FROM claims WHERE claim=?',(plan.claim,)).fetchone() is not None
            if exists != (staged is not None):
                raise Conflict('managed claim is orphaned or missing; refusing adoption or recreation')
            state = self._stage_in_transaction(plan)
            if staged is None:
                self.db.execute('UPDATE drop_spawns SET staged_claim=? WHERE encounter=?',
                                (plan.claim,current.encounter.hex))
            return state
