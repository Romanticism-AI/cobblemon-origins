"""Unregistered durable cross-owner gear-title handover. No native write or item issuer."""
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol
from uuid import UUID,uuid4
from hashlib import sha256
import json
import os
import sqlite3

from private_slots import OwnedItem,Refused,SLOTS,_EquipmentSlots,_text,_uuid,ITEM,PIN,FAMILY,SPECIES

SCHEMA='origins/native-equipment-handover/1'
MAX=2**63-1
OFFER_TICKS=20


def need(condition,why):
    if not condition:raise Refused(why)


def sane(v,lo=0,hi=MAX):return type(v) is int and lo<=v<=hi


def canonical(v):
    def default(a):
        if type(a) is UUID:return _uuid(a)
        raise TypeError('not a native scope value')
    return json.dumps(asdict(v),sort_keys=True,separators=(',',':'),default=default).encode()


def digest(v):return sha256(canonical(v)).hexdigest()


def wire_item(v):
    return OwnedItem(UUID(hex=v['owner']),UUID(hex=v['instance']),v['item_key'],v['slot_kind'],
        v['identity_evidence'],v['family'],v['species'],v['grade'])


def item_fields(row):
    return row.item_key,row.slot_kind,row.family,row.species,row.grade


def valid_item(item):
    if type(item) is not OwnedItem:return False
    _uuid(item.owner);_uuid(item.instance)
    exact=_text(item.item_key,ITEM) and item.slot_kind in set(SLOTS.values()) and _text(item.identity_evidence,PIN)
    if not exact:return False
    if item.family is None and item.species is None:
        return not item.item_key.startswith('origins_signature:') and (item.grade is None or sane(item.grade,1,3))
    return _text(item.family,FAMILY) and _text(item.species,SPECIES) and sane(item.grade,1,3)


def agree(f,*a):
    one=f(*a)
    need(one is not None and one==f(*a),'current native evidence absent or changed')
    return one


@dataclass(frozen=True)
class Genesis:
    world:UUID
    native_save:str
    item:OwnedItem
    original_issued_epoch:int
    custody_durable:bool


@dataclass(frozen=True)
class Seat:
    owner:UUID
    session:UUID
    world:UUID
    tick:int
    realm:int
    slots_revision:int
    slots_digest:str
    authenticated:bool


@dataclass(frozen=True)
class Terms:
    world:UUID
    nonce:UUID
    sender:UUID
    recipient:UUID
    serial:UUID
    epoch:int


@dataclass(frozen=True)
class Consent:
    owner:UUID
    session:UUID
    terms_digest:str
    tick:int
    slots_revision:int
    concrete_slot:int
    accepted:bool


@dataclass(frozen=True)
class View:
    terms:Terms
    sender:Seat
    recipient:Seat
    sender_slot:int
    recipient_slot:int
    observed_item:OwnedItem
    recipient_slot_empty:bool
    sender_unique_serial:bool
    recipient_no_serial:bool
    consents:tuple


@dataclass(frozen=True)
class Transfer:
    terms:Terms
    before:View
    id:UUID
    expires:int


@dataclass(frozen=True)
class Dispatch:
    plan:Transfer
    current:View
    transfer_digest:str


@dataclass(frozen=True)
class Side:
    previous:Seat
    after_revision:int
    after_slots_digest:str
    position:int
    serial_copies:int
    exact_slot_empty:bool


@dataclass(frozen=True)
class NativeCommit:
    transaction:UUID
    transfer_digest:str
    world:UUID
    saved_at:int
    atomic_revision_witness:str
    sender:Side
    recipient:Side
    item:OwnedItem
    epoch:int
    atomic_both_persisted:bool


class Host(Protocol):
    # No native interface is registered. Never derive these facts from a packet, raw
    # custom_data, another character's owner-authored marker, or two separate saves.
    def saved_tick(self,world:UUID)->int|None: ...
    def original(self,world:UUID,serial:UUID)->Genesis|None: ...
    def current(self,terms:Terms)->View|None: ...
    def atomically_committed(self,transfer:Transfer)->NativeCommit|None: ...


class HandoverSlots(_EquipmentSlots):
    """Additive custody gate using the same transaction lock as the equipment ledger."""
    def __init__(self,path,authority,host:Host,world:UUID,*,signature_pilot=None):
        _uuid(world);need(host is not None,'closed native handover host required')
        self.world,self.host=world,host
        super().__init__(path,authority,signature_pilot=signature_pilot)
        try:
            self._db.execute('PRAGMA synchronous=EXTRA')
            with self._txn():
                self._db.execute('CREATE TABLE IF NOT EXISTS gear_title_metadata(schema TEXT NOT NULL,world TEXT NOT NULL)')
                exists=self._db.execute('SELECT schema,world FROM gear_title_metadata').fetchall()
                if not exists:self._db.execute('INSERT INTO gear_title_metadata VALUES(?,?)',(SCHEMA,world.hex))
                else:need(exists==[(SCHEMA,world.hex)],'wrong native custody world or schema')
                self._db.execute("""CREATE TABLE IF NOT EXISTS gear_title(
                    serial TEXT PRIMARY KEY, owner TEXT NOT NULL, epoch INTEGER NOT NULL,
                    proof TEXT NOT NULL, item_json TEXT NOT NULL, pending TEXT UNIQUE)""")
                self._db.execute("""CREATE TABLE IF NOT EXISTS gear_title_history(
                    serial TEXT NOT NULL,epoch INTEGER NOT NULL,owner TEXT NOT NULL,
                    proof TEXT NOT NULL,native_save TEXT NOT NULL UNIQUE,
                    PRIMARY KEY(serial,epoch),UNIQUE(serial,proof))""")
                self._db.execute("""CREATE TABLE IF NOT EXISTS gear_handover(
                    id TEXT PRIMARY KEY, nonce TEXT NOT NULL UNIQUE, digest TEXT NOT NULL UNIQUE,
                    serial TEXT NOT NULL, plan TEXT NOT NULL, state TEXT NOT NULL
                    CHECK(state IN ('prepared','dispatched','settled','expired')),
                    dispatched_tick INTEGER)""")
                self._db.execute("""CREATE TABLE IF NOT EXISTS gear_handover_seats(
                    owner TEXT PRIMARY KEY, transaction_id TEXT NOT NULL)""")
                # Races with another connection using the exact ten-slot v1/v2 table are
                # serialized under BEGIN IMMEDIATE, even if that connection lacks this wrapper.
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS gear_custody_admission
                    BEFORE INSERT ON equipment_slots_v1
                    WHEN EXISTS(SELECT 1 FROM gear_title
                        WHERE serial=NEW.instance AND (pending IS NOT NULL OR owner<>NEW.owner
                              OR proof<>NEW.identity_evidence OR json_extract(item_json,'$.item_key')<>NEW.item_key
                              OR json_extract(item_json,'$.family') IS NOT NEW.family
                              OR json_extract(item_json,'$.species') IS NOT NEW.species))
                    BEGIN SELECT RAISE(ABORT,'unsettled or stale equipment custody'); END""")
            fd=os.open(path.resolve().parent,os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(fd)
            finally:os.close(fd)
        except BaseException:
            self.close();raise

    def _validate_item(self,owner,slot,instance):
        item,affinity=super()._validate_item(owner,slot,instance)
        row=self._db.execute('SELECT item_json,pending FROM gear_title WHERE serial=?',(_uuid(instance),)).fetchone()
        if row is not None:
            need(row[1] is None and item==wire_item(json.loads(row[0])),
                 'unsettled or stale owned equipment generation')
        return item,affinity

    def title(self,serial):
        row=self._db.execute('SELECT item_json,epoch,pending FROM gear_title WHERE serial=?',(_uuid(serial),)).fetchone()
        need(row is not None,'missing durable native title')
        return wire_item(json.loads(row[0])),row[1],row[2]

    def register_issued(self,serial):
        iid=_uuid(serial)
        with self._txn():
            v=agree(self.host.original,self.world,serial)
            need(type(v) is Genesis and v.world==self.world and v.custody_durable is True
                 and valid_item(v.item) and v.item.instance==serial and sane(v.original_issued_epoch,1,1)
                 and _text(v.native_save,PIN),'existing native durable issuance required')
            need(self._db.execute('SELECT 1 FROM gear_title WHERE serial=?',(iid,)).fetchone() is None
                 and self._db.execute('SELECT 1 FROM equipment_slots_v1 WHERE instance=?',(iid,)).fetchone() is None,
                 'not a fresh title or still equipped')
            self._db.execute('INSERT INTO gear_title VALUES(?,?,?,?,?,NULL)',
                (iid,v.item.owner.hex,1,v.item.identity_evidence,canonical(v.item).decode()))
            self._db.execute('INSERT INTO gear_title_history VALUES(?,?,?,?,?)',
                (iid,1,v.item.owner.hex,v.item.identity_evidence,v.native_save))

    def read_view(self,t):
        v=agree(self.host.current,t)
        need(type(v) is View and v.terms==t and v.recipient_slot_empty is True
             and v.sender_unique_serial is True and v.recipient_no_serial is True
             and valid_item(v.observed_item) and sane(v.sender_slot,0,35) and sane(v.recipient_slot,0,35),
             'exact native source slot and receiver capacity required')
        for seat,owner in ((v.sender,t.sender),(v.recipient,t.recipient)):
            need(type(seat) is Seat and seat.owner==owner and seat.world==t.world
                 and _uuid(seat.session) and seat.authenticated is True and sane(seat.realm,1,3)
                 and sane(seat.tick,0,MAX-OFFER_TICKS) and sane(seat.slots_revision)
                 and _text(seat.slots_digest,PIN),'independent current native seats required')
        need(v.sender.tick==v.recipient.tick and v.sender.session!=v.recipient.session,
             'not two separate authenticated account sessions in one tick')
        need(type(v.consents) is tuple and len(v.consents)==2,'both exact native consents required')
        for c,seat,slot in zip(v.consents,(v.sender,v.recipient),(v.sender_slot,v.recipient_slot),strict=True):
            need(type(c) is Consent and c.accepted is True and sane(c.tick,max(0,seat.tick-OFFER_TICKS),seat.tick)
                 and (c.owner,c.session,c.terms_digest,c.slots_revision,c.concrete_slot)==
                     (seat.owner,seat.session,digest(t),seat.slots_revision,slot)
                 and sane(c.slots_revision) and sane(c.concrete_slot,0,35),'both exact native consents required')
        return v

    def prepare(self,t):
        need(type(t) is Terms and t.world==self.world and t.sender!=t.recipient and sane(t.epoch,1,MAX-1),
             'wrong or invalid handover terms')
        for u in (t.nonce,t.sender,t.recipient,t.serial):_uuid(u)
        with self._txn():
            old,epoch,pending=self.title(t.serial)
            need((old.owner,epoch,pending)==(t.sender,t.epoch,None)
                 and self._db.execute('SELECT 1 FROM equipment_slots_v1 WHERE instance=?',(t.serial.hex,)).fetchone() is None,
                 'clear the exact current equip binding before handover')
            need(self._db.execute('SELECT 1 FROM gear_handover WHERE nonce=?',(t.nonce.hex,)).fetchone() is None,
                 'handover nonce already used')
            need(self._db.execute('SELECT 1 FROM gear_handover_seats WHERE owner IN (?,?)',
                    (t.sender.hex,t.recipient.hex)).fetchone() is None,'native inventory already reserved for handover')
            v=self.read_view(t)
            need(v.observed_item==old,'sender native stack is not current title')
            transfer=Transfer(t,v,uuid4(),v.sender.tick+OFFER_TICKS)
            self._db.execute('INSERT INTO gear_handover VALUES(?,?,?,?,?,\'prepared\',NULL)',
                (transfer.id.hex,t.nonce.hex,digest(transfer),t.serial.hex,canonical(transfer).decode()))
            self._db.executemany('INSERT INTO gear_handover_seats VALUES(?,?)',
                    ((t.sender.hex,transfer.id.hex),(t.recipient.hex,transfer.id.hex)))
            self._db.execute('UPDATE gear_title SET pending=? WHERE serial=?',(transfer.id.hex,t.serial.hex))
        return transfer

    def _seats_held(self,transfer):
        rows=self._db.execute('SELECT owner FROM gear_handover_seats WHERE transaction_id=?',
                         (transfer.id.hex,)).fetchall()
        return sorted(r[0] for r in rows)==sorted((transfer.terms.sender.hex,transfer.terms.recipient.hex))

    def _status(self,transfer):
        need(type(transfer) is Transfer and transfer.terms.world==self.world,'incorrect saved transfer world')
        row=self._db.execute('SELECT plan,digest,state,dispatched_tick FROM gear_handover WHERE id=?',
                             (_uuid(transfer.id),)).fetchone()
        need(row is not None and row[:2]==(canonical(transfer).decode(),digest(transfer)),
             'transfer differs from durable immutable intent')
        return row[2:]

    def restart_plan(self,transaction):
        row=self._db.execute('SELECT plan FROM gear_handover WHERE id=?',(_uuid(transaction),)).fetchone()
        need(row is not None,'unknown handover generation')
        d=json.loads(row[0])
        t=d['terms'];v=d['before']
        terms=Terms(*(UUID(hex=t[k]) for k in ('world','nonce','sender','recipient','serial')),t['epoch'])
        def seat(s):
            return Seat(*(UUID(hex=s[k]) for k in ('owner','session','world')),
                        s['tick'],s['realm'],s['slots_revision'],s['slots_digest'],s['authenticated'])
        view=View(terms,seat(v['sender']),seat(v['recipient']),v['sender_slot'],v['recipient_slot'],
                  wire_item(v['observed_item']),v['recipient_slot_empty'],v['sender_unique_serial'],
                  v['recipient_no_serial'],tuple(Consent(UUID(hex=c['owner']),UUID(hex=c['session']),c['terms_digest'],
                                                        c['tick'],c['slots_revision'],c['concrete_slot'],c['accepted']) for c in v['consents']))
        plan=Transfer(terms,view,UUID(hex=d['id']),d['expires'])
        self._status(plan)
        return plan

    def dispatch_once(self,transfer):
        with self._txn():
            state,_=self._status(transfer)
            need(state=='prepared' and self._seats_held(transfer),'native handover already dispatched or seats unavailable; wait for durable evidence')
            v=self.read_view(transfer.terms)
            old=transfer.before
            need(old.sender.tick<=v.sender.tick<=transfer.expires
                 and v.sender==Seat(old.sender.owner,old.sender.session,old.sender.world,v.sender.tick,
                                    old.sender.realm,old.sender.slots_revision,old.sender.slots_digest,True)
                 and v.recipient==Seat(old.recipient.owner,old.recipient.session,old.recipient.world,v.recipient.tick,
                                    old.recipient.realm,old.recipient.slots_revision,old.recipient.slots_digest,True)
                 and (v.sender_slot,v.recipient_slot,v.observed_item,v.consents)==
                      (old.sender_slot,old.recipient_slot,old.observed_item,old.consents),
                 'trade seats, slot generations, credential or lifetime changed')
            self._db.execute("UPDATE gear_handover SET state='dispatched',dispatched_tick=? WHERE id=?",
                             (v.sender.tick,transfer.id.hex))
        # Returning this once does not mean an inventory operation took place.
        return Dispatch(transfer,v,digest(transfer))

    def expire_prepared(self,transfer):
        # Never expire/release uncertain native work after dispatch, even well after its window.
        with self._txn():
            state,_=self._status(transfer)
            if state!='prepared':return False
            now=agree(self.host.saved_tick,self.world)
            if not sane(now,transfer.expires+1):return False
            pending=self.title(transfer.terms.serial)[2]
            need(pending==transfer.id.hex and self._seats_held(transfer),'unrelated title generation or missing seats')
            self._db.execute("UPDATE gear_handover SET state='expired' WHERE id=?",(transfer.id.hex,))
            self._db.execute('UPDATE gear_title SET pending=NULL WHERE serial=?',(transfer.terms.serial.hex,))
            self._db.execute('DELETE FROM gear_handover_seats WHERE transaction_id=?',(transfer.id.hex,))
            return True

    def settle(self,transfer):
        with self._txn():
            state,dispatched=self._status(transfer)
            if state=='settled':return 'replay'
            need(state=='dispatched' and self._seats_held(transfer),'no dispatched native transaction and exact seats')
            t=transfer.terms
            old,ep,held=self.title(t.serial)
            need((old.owner,ep,held)==(t.sender,t.epoch,transfer.id.hex),'wrong unsettled title')
            a=agree(self.host.atomically_committed,transfer)
            now=agree(self.host.saved_tick,self.world)
            v=transfer.before
            need(type(a) is NativeCommit and (a.transaction,a.transfer_digest,a.world,a.epoch)==
                 (transfer.id,digest(transfer),self.world,ep+1) and a.atomic_both_persisted is True
                 and sane(a.saved_at,dispatched,transfer.expires) and sane(now,a.saved_at)
                 and _text(a.atomic_revision_witness,PIN)
                 and valid_item(a.item) and (a.item.owner,a.item.instance)==(t.recipient,t.serial)
                 and item_fields(a.item)==item_fields(old),'exact independently authenticated joint save required')
            for side,prior,slot,count,empty in ((a.sender,v.sender,v.sender_slot,0,True),
                                                (a.recipient,v.recipient,v.recipient_slot,1,False)):
                need(type(side) is Side and side.previous==prior and sane(side.position,slot,slot)
                     and sane(side.serial_copies,count,count) and side.exact_slot_empty is empty
                     and sane(side.after_revision,prior.slots_revision+1)
                     and _text(side.after_slots_digest,PIN) and side.after_slots_digest!=prior.slots_digest,
                     'native save lacks exact source removal or destination receipt')
            need(self._db.execute('SELECT 1 FROM gear_title_history WHERE (serial=? AND proof=?) OR native_save=?',
                     (t.serial.hex,a.item.identity_evidence,a.atomic_revision_witness)).fetchone() is None,
                 'old issuance fingerprint or native save replayed')
            self._db.execute('INSERT INTO gear_title_history VALUES(?,?,?,?,?)',
                (t.serial.hex,ep+1,t.recipient.hex,a.item.identity_evidence,a.atomic_revision_witness))
            self._db.execute('UPDATE gear_title SET owner=?,epoch=?,proof=?,item_json=?,pending=NULL WHERE serial=?',
                (t.recipient.hex,ep+1,a.item.identity_evidence,canonical(a.item).decode(),t.serial.hex))
            self._db.execute("UPDATE gear_handover SET state='settled' WHERE id=?",(transfer.id.hex,))
            self._db.execute('DELETE FROM gear_handover_seats WHERE transaction_id=?',(transfer.id.hex,))
        return 'settled'


def open_handover(path):
    raise PermissionError('no reviewed native equipment trade or issuance host registered')
