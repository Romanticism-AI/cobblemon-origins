"""Unregistered source-only native genesis journal. No inventory write or receipt issuer."""
from dataclasses import dataclass
from uuid import UUID

from native_title_handover import HandoverSlots, agree, canonical, digest, need, sane, valid_item, wire_item
from private_slots import OwnedItem, PIN, _text, _uuid
import json


@dataclass(frozen=True)
class PaidIntent:
    world: UUID
    payment: UUID
    session: UUID
    item: OwnedItem
    slot: int
    pre_record_generation: int
    pre_record_digest: str


@dataclass(frozen=True)
class PrimaryProof:
    intent: PaidIntent
    receipt_fingerprint: str
    generation: int
    primary_digest: str
    slot: int
    epoch: int
    primary_durable: bool


def validate_intent(i, world):
    need(type(i) is PaidIntent and i.world == world and valid_item(i.item), 'not exact paid native intent')
    _uuid(i.payment);_uuid(i.session)
    need(sane(i.slot,0,35) and sane(i.pre_record_generation,0,2**63-2)
         and _text(i.pre_record_digest,PIN), 'not exact pre-save record')


class IssuanceSlots(HandoverSlots):
    """Same SQLite transaction lock as ten-slot equip and title registration."""
    def __init__(self,path,authority,host,world,*,signature_pilot=None):
        super().__init__(path,authority,host,world,signature_pilot=signature_pilot)
        try:
            with self._txn():
                self._db.execute("""CREATE TABLE IF NOT EXISTS gear_genesis_issuance_v1(
                    serial TEXT PRIMARY KEY, payment TEXT NOT NULL UNIQUE, world TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    scope TEXT NOT NULL UNIQUE, plan TEXT NOT NULL,
                    phase TEXT NOT NULL CHECK(phase IN ('reserved','dispatched','adopted')),
                    proof_digest TEXT UNIQUE)""")
                self._db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS gear_genesis_one_unsettled_owner_v1
                    ON gear_genesis_issuance_v1(owner) WHERE phase<>'adopted'""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS gear_genesis_guard_equipment_v1
                    BEFORE INSERT ON equipment_slots_v1 WHEN EXISTS(
                       SELECT 1 FROM gear_genesis_issuance_v1 WHERE serial=NEW.instance AND phase<>'adopted')
                    BEGIN SELECT RAISE(ABORT,'unsettled equipment issuance'); END""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS gear_genesis_guard_legacy_title_v1
                    BEFORE INSERT ON gear_title WHEN EXISTS(
                       SELECT 1 FROM gear_genesis_issuance_v1 WHERE serial=NEW.serial AND phase<>'adopted')
                    BEGIN SELECT RAISE(ABORT,'unsettled equipment issuance'); END""")
        except BaseException:
            self.close()
            raise

    def _current(self, serial):
        i=agree(self.host.durable_paid_genesis,self.world,serial)
        validate_intent(i,self.world)
        need(i.item.instance==serial,'wrong reserved serial')
        return i

    def _exact(self, i, phase):
        validate_intent(i,self.world)
        row=self._db.execute('SELECT scope,plan,phase FROM gear_genesis_issuance_v1 WHERE serial=?',
                             (_uuid(i.item.instance),)).fetchone()
        need(row==(digest(i),canonical(i).decode(),phase),'wrong genesis state or intent')
        return row

    def reserve(self, serial):
        key=_uuid(serial)
        with self._txn():
            i=self._current(serial)
            for table,column,value in (('gear_title','serial',key),('equipment_slots_v1','instance',key),
                                       ('gear_genesis_issuance_v1','serial',key),
                                       ('gear_genesis_issuance_v1','payment',_uuid(i.payment))):
                need(self._db.execute(f'SELECT 1 FROM {table} WHERE {column}=?',(value,)).fetchone() is None,
                     'serial or payment already spent or occupied')
            owner=_uuid(i.item.owner)
            need(self._db.execute("""SELECT 1 FROM gear_genesis_issuance_v1
                          WHERE owner=? AND phase<>'adopted'""",(owner,)).fetchone() is None,
                 'owner already has unsettled equipment issuance')
            self._db.execute("""INSERT INTO gear_genesis_issuance_v1 VALUES(?,?,?,?,?,?,'reserved',NULL)""",
                             (key,_uuid(i.payment),_uuid(self.world),owner,digest(i),canonical(i).decode()))
        return i

    def recovery(self,serial):
        row=self._db.execute('SELECT world,scope,plan,phase FROM gear_genesis_issuance_v1 WHERE serial=?',
                             (_uuid(serial),)).fetchone()
        need(row is not None and row[0]==_uuid(self.world),'no reserved serial')
        raw=json.loads(row[2])
        i=PaidIntent(UUID(hex=raw['world']),UUID(hex=raw['payment']),UUID(hex=raw['session']),
                     wire_item(raw['item']),raw['slot'],raw['pre_record_generation'],raw['pre_record_digest'])
        validate_intent(i,self.world)
        need(row[1]==digest(i) and row[2]==canonical(i).decode(),'genesis recovery mismatch')
        return i,row[3]

    def dispatch_once(self,i):
        """Persist no-replay transition. Returned scope is not a native inventory writer."""
        with self._txn():
            self._exact(i,'reserved')
            need(self._current(i.item.instance)==i,'paid genesis changed before dispatch')
            self._db.execute("UPDATE gear_genesis_issuance_v1 SET phase='dispatched' WHERE serial=?",
                             (_uuid(i.item.instance),))
        return digest(i)

    def adopt(self,i):
        """Only already durable independent primary proof may publish an existing physical title."""
        with self._txn():
            self._exact(i,'dispatched')
            need(self._current(i.item.instance)==i,'paid genesis changed after dispatch')
            p=agree(self.host.durable_primary_genesis,self.world,i.item.instance)
            need(type(p) is PrimaryProof and p.intent==i and p.primary_durable is True
                 and sane(p.epoch,1,1) and sane(p.generation,i.pre_record_generation+1,i.pre_record_generation+1)
                 and sane(p.slot,i.slot,i.slot) and p.receipt_fingerprint==i.item.identity_evidence
                 and _text(p.primary_digest,PIN) and p.primary_digest!=i.pre_record_digest,
                 'no matching durable primary genesis proof')
            key,owner=_uuid(i.item.instance),_uuid(i.item.owner)
            need(self._db.execute('SELECT 1 FROM gear_title_history WHERE native_save=?',(p.primary_digest,)).fetchone() is None,
                 'durable primary proof already consumed')
            # All three writes commit or roll back together; no separate title admission window.
            self._db.execute("""UPDATE gear_genesis_issuance_v1 SET phase='adopted',proof_digest=? WHERE serial=?""",
                             (digest(p),key))
            self._db.execute('INSERT INTO gear_title VALUES(?,?,?,?,?,NULL)',
                             (key,owner,1,i.item.identity_evidence,canonical(i.item).decode()))
            self._db.execute('INSERT INTO gear_title_history VALUES(?,?,?,?,?)',
                             (key,1,owner,i.item.identity_evidence,p.primary_digest))
        return self.title(i.item.instance)
