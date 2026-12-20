"""OFF: persistent equipment intentions, never the Minecraft inventory."""
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol
from uuid import UUID, uuid4
import re
import sqlite3
from contextlib import contextmanager

SLOTS = {
    'head': 'head', 'chest': 'chest', 'legs': 'legs', 'feet': 'feet',
    'necklace': 'necklace', 'ring_1': 'ring', 'ring_2': 'ring',
    'relic': 'relic', 'weapon': 'weapon', 'shield': 'shield',
}


class Refused(ValueError):
    """A denied operation never mutates slots or the accepted-request ledger."""


@dataclass(frozen=True)
class OwnedItem:
    owner: UUID
    instance: UUID
    item_key: str
    slot_kind: str
    identity_evidence: str
    # Supplied by the trusted item authority's catalog definition, never from a client item tag.
    family: str | None = None
    species: str | None = None
    grade: int | None = None


@dataclass(frozen=True)
class SignatureEvidence:
    owner: UUID
    instance: UUID
    item_key: str
    family: str
    species: str
    # Exact affinity decision verified by the host for this owner and this piece.
    evidence_sha256: str


class _Authority(Protocol):
    """Future host's trusted, read-only verification boundary; never a packet schema."""

    def owned_item(self, owner: UUID, instance: UUID) -> OwnedItem | None: ...
    def signature_eligibility(self, item: OwnedItem) -> SignatureEvidence | None: ...


@dataclass(frozen=True)
class SlotBinding:
    slot: str
    instance: UUID
    item_key: str
    family: str | None
    species: str | None


@dataclass(frozen=True)
class EquipGeneration:
    """Internal exact-generation handle for authenticated host use; not a client credential."""
    owner: UUID
    slot: str
    instance: UUID
    equipped_by: UUID
    issued_evidence: str


@dataclass(frozen=True)
class ProfileSlot:
    slot: str
    status: Literal['empty', 'verified', 'unavailable']
    binding: SlotBinding | None = None


def open_equipment_slots(path: Path):
    raise PermissionError('equipment slots have no reviewed live Minecraft authority')


def _uuid(value):
    if not isinstance(value, UUID) or value.int == 0:
        raise Refused('expected nonzero authoritative UUID')
    return value.hex


def _text(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


PIN = r'[a-f0-9]{64}'
ITEM = r'[a-z0-9_.-]{1,64}:[a-z0-9_./-]{1,96}'
FAMILY = r'F00[1-9]|F0[1-8][0-9]|F090'
SPECIES = r'cobblemon:[a-z0-9_]{1,48}'


class _EquipmentSlots:
    """Trusted-server primitive; calls and provider results are never accepted from a client."""

    def __init__(self, path: Path, authority: _Authority, *, signature_pilot=None):
        # Host supplies its own dedicated DB directory; this module never handles profile/inventory files.
        if not isinstance(path, Path) or path.is_symlink() or authority is None:
            raise Refused('missing private storage or trusted authority')
        self._db = sqlite3.connect(path, isolation_level=None)
        self._authority = authority
        self._signature_pilot = signature_pilot
        slots = ', '.join(repr(slot) for slot in SLOTS)
        try:
            with self._txn():
                self._db.execute(f"""CREATE TABLE IF NOT EXISTS equipment_slots_v1(
                    owner TEXT NOT NULL, slot TEXT NOT NULL CHECK(slot IN ({slots})),
                    instance TEXT NOT NULL UNIQUE, item_key TEXT NOT NULL,
                    family TEXT, species TEXT,
                    identity_evidence TEXT NOT NULL, affinity_evidence TEXT,
                    PRIMARY KEY(owner, slot),
                    CHECK((family IS NULL)=(species IS NULL)),
                    CHECK((family IS NULL)=(affinity_evidence IS NULL)))""")
                self._db.execute(f"""CREATE TABLE IF NOT EXISTS equipment_requests_v1(
                    id TEXT PRIMARY KEY NOT NULL, owner TEXT NOT NULL,
                    action TEXT NOT NULL CHECK(action IN ('equip','unequip')),
                    slot TEXT NOT NULL CHECK(slot IN ({slots})), instance TEXT NOT NULL)""")
                self._db.execute("""CREATE TABLE IF NOT EXISTS equipment_removal_scope_v2(
                    request TEXT PRIMARY KEY NOT NULL, equipped_by TEXT NOT NULL,
                    issued_evidence TEXT NOT NULL,
                    FOREIGN KEY(request) REFERENCES equipment_requests_v1(id))""")
        except BaseException:
            self._db.close()
            raise

    def close(self):
        self._db.close()

    @contextmanager
    def _txn(self):
        self._db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self._db.execute('COMMIT')
        except BaseException:
            if self._db.in_transaction:
                self._db.execute('ROLLBACK')
            raise

    def _validate_item(self, owner, slot, instance):
        item = self._authority.owned_item(owner, instance)
        if (not isinstance(item, OwnedItem) or item.owner != owner or item.instance != instance
                or item.slot_kind != SLOTS[slot] or not _text(item.item_key, ITEM)
                or not _text(item.identity_evidence, PIN)):
            raise Refused('unverified item identity, ownership, or slot kind')
        # The reserved pilot namespace may never fall back to generic legacy signatures,
        # including an attempt to remove the expected family/grade from an instance.
        if item.item_key.startswith('origins_signature:'):
            if self._signature_pilot is None:
                raise Refused('pilot signature authority is off')
            proof=self._signature_pilot.verify(item)
            if self._authority.owned_item(owner,instance)!=item:
                raise Refused('issued item changed during signature verification')
        else:
            if item.family is None and item.species is None:
                return item, None
            if not _text(item.family, FAMILY) or not _text(item.species, SPECIES):
                raise Refused('unreviewed signature gear family or species')
            proof = self._authority.signature_eligibility(item)
        if (not isinstance(proof, SignatureEvidence)
                or (proof.owner, proof.instance, proof.item_key, proof.family, proof.species)
                != (owner, instance, item.item_key, item.family, item.species)
                or not _text(proof.evidence_sha256, PIN)):
            raise Refused('missing explicit signature eligibility')
        return item, proof.evidence_sha256

    def equip(self, owner: UUID, slot: str, instance: UUID, request: UUID) -> str:
        return self._write(owner, slot, instance, request, 'equip')

    def _generation_row(self, own, slot):
        return self._db.execute(
            """SELECT s.instance,s.identity_evidence,h.id,h.action,h.instance FROM equipment_slots_v1 s
               JOIN equipment_requests_v1 h ON h.owner=s.owner AND h.slot=s.slot
               WHERE s.owner=? AND s.slot=? ORDER BY h.rowid DESC LIMIT 1""",(own,slot)).fetchone()

    def equipped_generation(self, owner: UUID, slot: str) -> EquipGeneration | None:
        """Fetch a scoped handle before a removal is queued; raw history stays private."""
        if not isinstance(slot,str) or slot not in SLOTS:
            raise Refused('unknown equipment slot')
        row=self._generation_row(_uuid(owner),slot)
        if row is None or row[3:]!=('equip',row[0]) or not _text(row[1],PIN):
            return None
        return EquipGeneration(owner,slot,UUID(hex=row[0]),UUID(hex=row[2]),row[1])

    def unequip(self, owner: UUID, slot: str, expected_instance: UUID, request: UUID,
                *, generation: EquipGeneration | None = None) -> str:
        # Capture the generation when the removal is first requested. Looking it up
        # later would turn a delayed click into permission for a replacement.
        if (type(generation) is not EquipGeneration
                or (generation.owner,generation.slot,generation.instance)!=(owner,slot,expected_instance)
                or not _text(generation.issued_evidence,PIN)):
            raise Refused('exact accepted equip generation required')
        scope=(_uuid(generation.equipped_by),generation.issued_evidence)
        return self._write(owner,slot,expected_instance,request,'unequip',scope)

    def _write(self, owner, slot, instance, request, action, scope=None):
        if not isinstance(slot, str) or slot not in SLOTS:
            raise Refused('unknown equipment slot')
        own, iid, rid = _uuid(owner), _uuid(instance), _uuid(request)
        intent = (own, action, slot, iid)
        with self._txn():
            old = self._db.execute('SELECT owner,action,slot,instance FROM equipment_requests_v1 WHERE id=?',
                                   (rid,)).fetchone()
            if old is not None:
                if old != intent:
                    raise Refused('request identity already bound to a different operation')
                if action=='unequip':
                    prior=self._db.execute('SELECT equipped_by,issued_evidence FROM equipment_removal_scope_v2 WHERE request=?',
                                           (rid,)).fetchone()
                    if prior!=scope:
                        raise Refused('legacy or different removal generation cannot replay')
                return 'replay'  # Never restores or removes a slot, even if the original operation was undone.
            occupant = self._db.execute('SELECT instance FROM equipment_slots_v1 WHERE owner=? AND slot=?',
                                        (own, slot)).fetchone()
            if action == 'equip':
                if occupant is not None:
                    raise Refused('remove the current instance explicitly before another equip')
                item, affinity = self._validate_item(owner, slot, instance)
                if self._db.execute('SELECT 1 FROM equipment_slots_v1 WHERE instance=?',(iid,)).fetchone():
                    raise Refused('same item instance already equipped')
                self._db.execute('INSERT INTO equipment_slots_v1 VALUES(?,?,?,?,?,?,?,?)',
                                 (own, slot, iid, item.item_key, item.family, item.species,
                                  item.identity_evidence, affinity))
            else:
                # Removing the actor's existing binding is safe after ownership or affinity loss.
                if (occupant != (iid,) or scope is None
                        or self._generation_row(own,slot)!=(iid,scope[1],scope[0],'equip',iid)):
                    raise Refused('slot no longer holds the expected exact equip generation')
                self._db.execute('DELETE FROM equipment_slots_v1 WHERE owner=? AND slot=?',(own,slot))
            self._db.execute('INSERT INTO equipment_requests_v1 VALUES(?,?,?,?,?)',(rid,*intent))
            if action=='unequip':
                self._db.execute('INSERT INTO equipment_removal_scope_v2 VALUES(?,?,?)',(rid,*scope))
        return 'applied'

    def reconcile_pilot_revocation(self, owner: UUID, slot: str, instance: UUID, equip_request: UUID) -> bool:
        """Trusted host's exact-generation reconciliation, not an externally callable command.

        No current authority or a stale handle is a no-op. Confirmed revocation
        atomically clears only this recorded intent; no native inventory is changed.
        """
        if self._signature_pilot is None or slot not in SLOTS:
            return False
        own,iid,generation=_uuid(owner),_uuid(instance),_uuid(equip_request)
        with self._txn():
            row=self._db.execute(
                """SELECT s.item_key,s.identity_evidence,h.id,h.action,h.instance FROM equipment_slots_v1 s
                   JOIN equipment_requests_v1 h ON h.owner=s.owner AND h.slot=s.slot
                   WHERE s.owner=? AND s.slot=? AND s.instance=?
                   ORDER BY h.rowid DESC LIMIT 1""",(own,slot,iid)).fetchone()
            if row is None or row[2:]!=(generation,'equip',iid) or not row[0].startswith('origins_signature:'):
                return False
            try:
                revoked=self._signature_pilot.revoked(owner,instance,row[0],row[1])
            except Exception:
                # A timeout, unknown authorization or malformed provider reply is not a durable revoke.
                return False
            if revoked is not True:
                return False
            self._db.execute('DELETE FROM equipment_slots_v1 WHERE owner=? AND slot=? AND instance=?',
                             (own,slot,iid))
            self._db.execute('INSERT INTO equipment_requests_v1 VALUES(?,?,?,?,?)',
                             (uuid4().hex,own,'unequip',slot,iid))
            return True

    def snapshot(self, owner: UUID) -> tuple[SlotBinding, ...]:
        """Read stored intentions, not live ownership or authority to use an effect."""
        rows = self._db.execute('SELECT slot,instance,item_key,family,species FROM equipment_slots_v1 WHERE owner=?',
                                (_uuid(owner),)).fetchall()
        current = {r[0]: SlotBinding(r[0], UUID(hex=r[1]), *r[2:]) for r in rows}
        return tuple(current[slot] for slot in SLOTS if slot in current)


    def _view_revision(self, owner):
        # Read the intended binding and its durable accepted-write revision
        # from one SQLite statement/snapshot. Replays and refusals add no rows.
        # rowid orders the append-only history for the consistency check;
        # the actual ABA discriminator is the per-slot accepted-row count.
        keys=', '.join(f'({slot!r})' for slot in SLOTS)
        rows=self._db.execute(f"""
            WITH expected(slot) AS (VALUES {keys}),
            history AS (
                SELECT slot, action, instance,
                       COUNT(*) OVER (PARTITION BY slot) AS revision,
                       ROW_NUMBER() OVER (PARTITION BY slot ORDER BY rowid DESC) AS latest
                FROM equipment_requests_v1 WHERE owner=:owner
            )
            SELECT e.slot,s.instance,s.item_key,s.family,s.species,s.identity_evidence,
                   COALESCE(h.revision,0),h.action,h.instance
            FROM expected e
            LEFT JOIN equipment_slots_v1 s ON s.owner=:owner AND s.slot=e.slot
            LEFT JOIN history h ON h.slot=e.slot AND h.latest=1
        """,{'owner':_uuid(owner)}).fetchall()
        return {
            slot: (
                None if iid is None else SlotBinding(slot,UUID(hex=iid),key,family,species),
                revision, evidence,
                # Older/foreign rows without an accepted matching equip are
                # readable as raw intent only; they cannot verify the profile.
                action in (None,'unequip') if iid is None else action=='equip' and last_iid==iid,
            )
            for slot,iid,key,family,species,evidence,revision,action,last_iid in rows
        }

    def validated_profile(self, owner: UUID) -> tuple[ProfileSlot, ...]:
        """Describe all slots using live read-only authority. Not an equip or use permission."""
        old=self._view_revision(owner)
        valid={}
        for slot,(binding,_,evidence,consistent) in old.items():
            if binding is None or not consistent:
                continue
            try:
                item, _ = self._validate_item(owner, slot, binding.instance)
            except Exception:
                # Refusal, transport failure or malformed authority response affects this slot
                # only. Do not expose stale item identifiers, proof contents or provider errors.
                continue
            # Same public definition or serial is not the same issued native stack.
            # Affinity is checked independently now; the issuance fingerprint is immutable.
            if ((item.item_key,item.family,item.species,item.identity_evidence)
                    ==(binding.item_key,binding.family,binding.species,evidence)):
                valid[slot] = binding
        now=self._view_revision(owner)
        rows=[]
        for slot in SLOTS:
            binding,_,_,consistent=now[slot]
            if old[slot]!=now[slot] or not consistent:
                # Even remove→re-equip of an equal binding needs a new authority read.
                rows.append(ProfileSlot(slot, 'unavailable'))
            elif binding is None:
                rows.append(ProfileSlot(slot, 'empty'))
            elif slot in valid:
                rows.append(ProfileSlot(slot, 'verified', valid[slot]))
            else:
                rows.append(ProfileSlot(slot, 'unavailable'))
        return tuple(rows)
