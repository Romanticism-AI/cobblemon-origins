"""OFF: durable two-account barter plan, handoff and verified atomic receipt, no native writer."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from typing import Protocol
from uuid import UUID

import private_barter as barter

HEX=re.compile('[0-9a-f]{64}')
MAX=2**63-1


def need(ok,reason):
    if not ok:raise barter.Refused(reason)
def uuid(value):
    need(type(value) is UUID and value.int!=0,'exact nonzero native ID required')
    return value.hex
def stamp(value):
    return isinstance(value,str) and HEX.fullmatch(value) is not None
def serial(value):
    return json.dumps(asdict(value),default=uuid,sort_keys=True,separators=(',',':')).encode()


@dataclass(frozen=True)
class Avatar:
    observation: barter.Player
    session: UUID
    inventory_revision: int
    native_slots_sha256: str
    unit_fingerprints: tuple
    # Host proves exact native account, owned issued tool and full current 36 slots.
    verified_native: bool


@dataclass(frozen=True)
class Approval:
    consent: barter.Consent
    account_session: UUID
    inventory_revision: int


@dataclass(frozen=True)
class CourtView:
    world: UUID
    rendezvous: UUID
    nonce: UUID
    tick: int
    geometry_sha256: str
    people: tuple[Avatar,Avatar]
    approvals: tuple[Approval,Approval]


@dataclass(frozen=True)
class Leg:
    owner: UUID
    session: UUID
    revision: int
    native_slots_sha256: str
    realm: int
    issuer: int
    wear: int
    feet: tuple[int,int,int]
    approval_tick: int
    outgoing_slot: int
    incoming_slot: int
    repair_stock_retained: int
    before: tuple
    after: tuple
    units_before: tuple
    units_after: tuple


@dataclass(frozen=True)
class Trade:
    world: UUID
    request: UUID
    rendezvous: UUID
    nonce: UUID
    geometry_sha256: str
    prepared_tick: int
    expires: int
    dry_quote_sha256: str
    legs: tuple[Leg,Leg]


@dataclass(frozen=True,eq=False)
class Handoff:
    trade: Trade
    tick: int


@dataclass(frozen=True)
class SideCommit:
    owner: UUID
    session: UUID
    before_revision: int
    after_revision: int
    before_native_slots_sha256: str
    after_native_slots_sha256: str
    before: tuple
    after: tuple
    units_before: tuple
    units_after: tuple


@dataclass(frozen=True)
class AtomicCommit:
    trade: Trade
    world: UUID
    committed_tick: int
    atomic_save_commit_sha256: str
    sides: tuple[SideCommit,SideCommit]


class Host(Protocol):
    def saved_tick(self,world: UUID)->int|None: ...
    def current_court(self,world: UUID,rendezvous: UUID,nonce: UUID)->CourtView|None:
        """One refreshed authoritative two-player read, not a caller packet or selector result."""
        ...
    def lookup_atomic_commit(self,trade: Trade)->AtomicCommit|None:
        """Authoritative native joint commit, never two independent player-save acknowledgements."""
        ...


def open_barter_settlement(path: Path):
    raise PermissionError('no reviewed native two-inventory barter writer is registered')


def _cell(value):
    return None if value is None else barter.Cell(barter.Stock(**value['item']),value['count'])


def _stock_wire(slots):
    need(type(slots) is tuple and len(slots)==36,'full paired native normal slots required')
    need(all(c is None or type(c) is barter.Cell and type(c.item) is barter.Stock
             and type(c.count) is int and 1<=c.count<=64 for c in slots),'malformed native inventory row')
    return json.dumps([asdict(c) if c is not None else None for c in slots],sort_keys=True,separators=(',',':'))


def _decode(payload):
    value=json.loads(payload)
    for field in ('world','request','rendezvous','nonce'):
        value[field]=UUID(hex=value[field])
    pairs=[]
    for side in value.pop('legs'):
        for field in ('owner','session'):side[field]=UUID(hex=side[field])
        for field in ('before','after'):side[field]=tuple(map(_cell,side[field]))
        side['feet']=tuple(side['feet'])
        side['units_before']=tuple(side['units_before'])
        side['units_after']=tuple(side['units_after'])
        pairs.append(Leg(**side))
    quote=Trade(**value,legs=tuple(pairs))
    need(serial(quote)==payload,'malformed retained full barter plan')
    return quote


class _BarterSettlement:
    """Private SQLite primitive; nothing invites a player or spends a native inventory."""
    def __init__(self,path: Path,world: UUID,archive_job: Path,host: Host, *, initialize_absent=False):
        key=uuid(world)
        need(isinstance(path,Path) and not path.is_symlink() and host is not None,'dedicated trusted trade journal required')
        barter.archive_feet(archive_job)
        need(type(initialize_absent) is bool,'explicit initialize choice required')
        path=path.absolute()
        if initialize_absent:
            flags=os.O_CREAT|os.O_EXCL|os.O_RDWR|getattr(os,'O_NOFOLLOW',0)
            with os.fdopen(os.open(path,flags,0o600),'wb'):
                pass
        else:
            need(path.is_file(),'retained barter database is missing')
        self.world=world; self.archive_job=archive_job; self.host=host;self._issued={}
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
        try:
            self.db.execute('PRAGMA foreign_keys=ON')
            need(self.db.execute('PRAGMA journal_mode').fetchone()==('delete',),'reviewed local rollback journal required')
            self.db.execute('PRAGMA synchronous=EXTRA')
            need(self.db.execute('PRAGMA synchronous').fetchone()==(3,),'forced barter journal required')
            with self._write():
                if initialize_absent:
                    self.db.execute('''CREATE TABLE barter_world(
                        one INTEGER PRIMARY KEY CHECK(one=1), world TEXT NOT NULL, geometry TEXT NOT NULL,
                        tick INTEGER NOT NULL CHECK(tick>=-1))''')
                    self.db.execute('INSERT INTO barter_world VALUES(1,?,?,-1)',(key,barter.NEUTRAL))
                    self.db.execute('''CREATE TABLE barter_orders(
                        request TEXT PRIMARY KEY, rendezvous TEXT NOT NULL, nonce TEXT NOT NULL,
                        plan BLOB NOT NULL, first_owner TEXT NOT NULL, second_owner TEXT NOT NULL,
                        expiry INTEGER NOT NULL, state TEXT NOT NULL CHECK(state IN ('P','H','D','S','X')),
                        handoff INTEGER, atomic_commit TEXT UNIQUE,
                        CHECK(first_owner!=second_owner), CHECK((state IN ('H','D','S'))=(handoff IS NOT NULL)),
                        CHECK((state='S')=(atomic_commit IS NOT NULL)), UNIQUE(rendezvous,nonce), UNIQUE(nonce))''')
                    self.db.execute('''CREATE TABLE barter_owner_locks(
                        owner TEXT PRIMARY KEY, request TEXT NOT NULL REFERENCES barter_orders(request))''')
                pair=self.db.execute('SELECT world,geometry FROM barter_world WHERE one=1').fetchone()
                need(pair==(key,barter.NEUTRAL),'different retained barter world or court')
                expected_tables={'barter_world','barter_orders','barter_owner_locks'}
                tables={r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                need(tables==expected_tables and self.db.execute('PRAGMA quick_check').fetchall()==[('ok',)]
                     and not self.db.execute('PRAGMA foreign_key_check').fetchall(),'retained barter schema/integrity differs')
            if initialize_absent:
                fd=os.open(path.parent,os.O_RDONLY|getattr(os,'O_DIRECTORY',0))
                try:os.fsync(fd)
                finally:os.close(fd)
        except BaseException:
            self.db.close();raise

    @contextmanager
    def _write(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction:self.db.execute('ROLLBACK')
            raise

    def close(self):
        self._issued.clear()
        self.db.close()

    def _clock(self):
        tick=self.host.saved_tick(self.world)
        need(type(tick) is int and 0<=tick<=MAX-barter.LEASE,'valid saved-world barter clock unavailable')
        record=self.db.execute('SELECT world,geometry,tick FROM barter_world WHERE one=1').fetchone()
        need(record is not None and record[:2]==(uuid(self.world),barter.NEUTRAL)
             and tick>=record[2],'barter clock or stable world identity changed')
        return tick

    def _dry_quote(self,view,actors,consents):
        return barter.evaluate_all_realms(tuple(actors),tuple(consents),session=view.rendezvous,nonce=view.nonce,
                                          tick=view.tick,archive_job=self.archive_job)

    def _view(self,rendezvous,nonce):
        tick=self._clock()
        view=self.host.current_court(self.world,rendezvous,nonce)
        need(type(view) is CourtView and view.world==self.world and view.rendezvous==rendezvous
             and view.nonce==nonce and view.geometry_sha256==barter.NEUTRAL
             and type(view.tick) is int and view.tick==tick
             and type(view.people) is tuple and len(view.people)==2
             and type(view.approvals) is tuple and len(view.approvals)==2,'exact paired barter court observation required')
        actors=[]; consents=[]
        for a,proof in zip(view.people,view.approvals,strict=True):
            need(type(a) is Avatar and type(a.observation) is barter.Player and a.verified_native is True
                 and type(a.inventory_revision) is int and 0<=a.inventory_revision<MAX
                 and stamp(a.native_slots_sha256)
                 and type(proof) is Approval and type(proof.consent) is barter.Consent
                 and proof.account_session==a.session and type(proof.inventory_revision) is int
                 and proof.inventory_revision==a.inventory_revision,'native session/consent revision mismatch')
            uuid(a.observation.uuid);uuid(a.session)
            _stock_wire(a.observation.inventory)
            need(type(a.unit_fingerprints) is tuple and len(a.unit_fingerprints)==36
                 and all(stamp(d) if cell is not None else d is None
                         for cell,d in zip(a.observation.inventory,a.unit_fingerprints,strict=True)),
                 'exact metadata fingerprint required for every occupied normal slot')
            actors.append(a.observation);consents.append(proof.consent)
        need(view.people[0].session!=view.people[1].session,'same native session cannot authorize both sides')
        dry=self._dry_quote(view,actors,consents)
        # A second identical dual read is required after computation; a singular live lookup can
        # otherwise pair one player's pre-change slot with another player's post-change consent.
        need(self.host.current_court(self.world,rendezvous,nonce)==view and self._clock()==tick,
             'barter court observation changed during validation')
        sides=[]
        for i,(a,proof,edit) in enumerate(zip(view.people,view.approvals,dry['plan'],strict=True)):
            p=a.observation; before=p.inventory; after=list(before)
            x,y=edit['offer']['slot'],edit['receive']['slot']
            after[x]=_cell(edit['offer']['after'])
            after[y]=_cell(edit['receive']['after'])
            units=list(a.unit_fingerprints)
            if after[x] is None:units[x]=None
            units[y]=view.people[1-i].unit_fingerprints[dry['plan'][1-i]['offer']['slot']]
            sides.append(Leg(p.uuid,a.session,a.inventory_revision,a.native_slots_sha256,p.realm,
                p.issuer_id,p.wear,p.feet,proof.consent.tick,x,y,edit['retained_repair_stock'],before,tuple(after),
                a.unit_fingerprints,tuple(units)))
        return tick,tuple(sides),dry['dry_quote_sha256']

    def _locks(self,trade):
        rid=uuid(trade.request)
        expected={uuid(leg.owner) for leg in trade.legs}
        got={r[0] for r in self.db.execute('SELECT owner FROM barter_owner_locks WHERE request=?',(rid,))}
        need(got==expected and len(got)==2,'retained two-owner barter lock was replaced')
        return rid

    def _expire_prepared(self,tick):
        for request, in self.db.execute("SELECT request FROM barter_orders WHERE state='P' AND expiry<?",(tick,)).fetchall():
            need(self.db.execute('DELETE FROM barter_owner_locks WHERE request=?',(request,)).rowcount==2,
                 'stale barter lost participant locks')
            self.db.execute("UPDATE barter_orders SET state='X' WHERE request=? AND state='P'",(request,))

    def prepare(self,armed,request,rendezvous,nonce):
        need(armed is True,'private native barter is off')
        rid=uuid(request); room=uuid(rendezvous); n=uuid(nonce)
        with self._write():
            tick,legs,dry=self._view(rendezvous,nonce)
            self._expire_prepared(tick)
            need(not self.db.execute('SELECT 1 FROM barter_orders WHERE request=? OR nonce=?',(rid,n)).fetchone(),
                 'barter request or consent nonce already used')
            owners=tuple(uuid(side.owner) for side in legs)
            need(not self.db.execute('SELECT 1 FROM barter_owner_locks WHERE owner IN (?,?)',owners).fetchone(),
                 'another unresolved barter already holds either participant')
            expires=min(tick+barter.LEASE,*(x.approval_tick+barter.LEASE for x in legs))
            order=Trade(self.world,request,rendezvous,nonce,barter.NEUTRAL,tick,expires,dry,legs)
            self.db.execute('INSERT INTO barter_orders VALUES(?,?,?,?,?,?,?,\'P\',NULL,NULL)',
                            (rid,room,n,serial(order),*owners,expires))
            self.db.executemany('INSERT INTO barter_owner_locks VALUES(?,?)',[(x,rid) for x in owners])
            self.db.execute('UPDATE barter_world SET tick=? WHERE one=1',(tick,))
        return order

    def recover(self,request):
        """Trusted internal read for reconciliation only, never duplicate handoff."""
        row=self.db.execute('SELECT plan,state FROM barter_orders WHERE request=?',(uuid(request),)).fetchone()
        if row is None:return None
        return _decode(row[0]),row[1]

    def handoff(self,armed,trade):
        need(armed is True and type(trade) is Trade,'private native barter is off')
        with self._write():
            row=self.db.execute('SELECT plan,state FROM barter_orders WHERE request=?',(uuid(trade.request),)).fetchone()
            need(row==(serial(trade),'P'),'exact unhanded barter required')
            rid=self._locks(trade)
            tick,legs,_=self._view(trade.rendezvous,trade.nonce)
            need(trade.prepared_tick<=tick<=trade.expires and legs==trade.legs,'stale/revoked barter or changed ownership')
            self.db.execute("UPDATE barter_orders SET state='H',handoff=? WHERE request=?",(tick,rid))
            self.db.execute('UPDATE barter_world SET tick=? WHERE one=1',(tick,))
        token=Handoff(trade,tick)
        self._issued[rid]=token
        return token

    def take_handoff(self,armed,token):
        """Guard one process-local dispatch. Recovered plan data never creates a token."""
        need(armed is True and type(token) is Handoff,'authentic current handoff token required')
        trade=token.trade
        rid=uuid(trade.request)
        need(self._issued.get(rid) is token,'expired, reconstructed or already consumed handoff')
        with self._write():
            row=self.db.execute('SELECT plan,state,handoff FROM barter_orders WHERE request=?',(rid,)).fetchone()
            need(row==(serial(trade),'H',token.tick),'retained handoff changed')
            self._locks(trade)
            tick,legs,_=self._view(trade.rendezvous,trade.nonce)
            need(tick==token.tick and legs==trade.legs,'handoff no longer matches this exact native tick')
            need(self.db.execute("UPDATE barter_orders SET state='D' WHERE request=? AND state='H'",(rid,)).rowcount==1,
                 'exact dispatch was not retained')
        del self._issued[rid]
        return trade

    @staticmethod
    def _verify_commit(trade,receipt,handoff):
        need(type(receipt) is AtomicCommit and receipt.trade==trade and receipt.world==trade.world
             and type(receipt.committed_tick) is int and handoff<=receipt.committed_tick<=trade.expires
             and stamp(receipt.atomic_save_commit_sha256) and type(receipt.sides) is tuple and len(receipt.sides)==2,
             'no exact joint native save receipt')
        for side,leg in zip(receipt.sides,trade.legs,strict=True):
            need(type(side) is SideCommit and (side.owner,side.session,side.before_revision,side.before_native_slots_sha256)
                 ==(leg.owner,leg.session,leg.revision,leg.native_slots_sha256)
                 and type(side.before_revision) is int and type(side.after_revision) is int
                 and side.after_revision==leg.revision+1 and stamp(side.after_native_slots_sha256)
                 and side.after_native_slots_sha256!=leg.native_slots_sha256
                 and _stock_wire(side.before)==_stock_wire(leg.before)
                 and _stock_wire(side.after)==_stock_wire(leg.after)
                 and type(side.units_before) is tuple and type(side.units_after) is tuple
                 and side.units_before==leg.units_before and side.units_after==leg.units_after,
                 'partial, reordered, reassigned or extra native inventory mutation')

    def settle(self,trade):
        """Observe and record one joint native save, or conservatively hold instead of guessing."""
        need(type(trade) is Trade,'typed exact barter plan required')
        rid=uuid(trade.request)
        row=self.db.execute('SELECT plan,state,handoff FROM barter_orders WHERE request=?',(rid,)).fetchone()
        need(row is not None and row[0]==serial(trade) and row[1] in ('D','S'),'exact dispatched barter required')
        if row[1]=='S':return None
        receipt=self.host.lookup_atomic_commit(trade)
        if receipt is None:return None
        self._verify_commit(trade,receipt,row[2])
        with self._write():
            current=self.db.execute('SELECT plan,state,handoff FROM barter_orders WHERE request=?',(rid,)).fetchone()
            if current==(row[0],'S',row[2]):return None
            need(current==row,'retained barter changed during native confirmation')
            tick=self._clock()
            need(receipt.committed_tick<=tick,'native commit is after the observed saved-world clock')
            self._locks(trade)
            need(not self.db.execute('SELECT 1 FROM barter_orders WHERE atomic_commit=?',
                 (receipt.atomic_save_commit_sha256,)).fetchone(),'joint native commit replay')
            self.db.execute("UPDATE barter_orders SET state='S',atomic_commit=? WHERE request=?",
                            (receipt.atomic_save_commit_sha256,rid))
            need(self.db.execute('DELETE FROM barter_owner_locks WHERE request=?',(rid,)).rowcount==2,
                 'private barter must release both or neither')
            self.db.execute('UPDATE barter_world SET tick=? WHERE one=1',(tick,))
        return True
