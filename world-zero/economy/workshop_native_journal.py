"""OFF write-ahead Workshop whole-state CAS coordinator; actual native host absent."""
from contextlib import contextmanager
from dataclasses import dataclass,asdict
from pathlib import Path
from typing import Protocol
import json,os,sqlite3
import workshop_native_cas as w
from iceglass_commercial_miner import Order,Receipt,Tool,Profile

SCHEMA='origins/workshop-whole-player-cas/1'
CURRENT_SCHEMA='origins/workshop-whole-player-cas/1/physical-shelf-31db'

@dataclass(frozen=True)
class SavedCommit:
    request:w.Request; before_sha:str; after_sha:str; after:w.Snapshot; native_player_save_sha:str
    same_file_inventory_and_progress:bool; same_file_nonce_marker:bool; durable_readback:bool

class Host(Protocol):
    # Coordinator is off-thread. Host must freeze owner under the real
    # server thread; no inventory, trade, death, logout or other transaction
    # may interleave. Server-thread atomic list CAS + same-file save with
    # marker/progress and durable readback are required, not registered here.
    def snapshot(self,owner:str)->w.Snapshot|None: ...
    def fresh_enrollment_authorized(self,owner:str,snapshot:w.Snapshot)->bool: ...
    def eligibility(self,request:w.Request,before:w.Snapshot)->w.Eligibility|None: ...
    def commit_once(self,plan:w.Plan)->None: ...
    def saved_commit(self,request:w.Request)->SavedCommit|None: ...


def snapshot_doc(d):
    p=d['progress'];progress=w.Progress(tuple(p['rank']),tuple(p['practice']),tuple(p['xp']),tuple(p['first_paid']))
    cells=tuple(None if c is None else w.Cell(**c) for c in d['cells'])
    return w.Snapshot(d['owner'],d['world'],d['session'],d['revision'],d['last_nonce'],d['selected'],cells,progress)
def receipt_doc(d):
    o=d['order'];order=Order(**{**o,'before':tuple(o['before']),'after':tuple(o['after'])})
    return Receipt(order,d['revision'],tuple(d['stock']),Tool(**d['tool']),d['slot'],d['atomic'])
def credit_doc(d):
    if d is None:return None
    p=d['earned'];profile=Profile(**{**p,'position':tuple(p['position']),'work_receipts':tuple(p['work_receipts'])})
    return w.CommercialCredit(receipt_doc(d['issuer']),receipt_doc(d['smelt']),profile,d['native_custody_sha'],d['native_same_file_verified'],d.get('geometry'),d.get('region'),d.get('qualification_pack'),d.get('commercial_pack'),d.get('issuer_native_payload'),d.get('smelt_native_payload'))
def eligibility_doc(d,request):return w.Eligibility(**{**d,'request':request,'credit':credit_doc(d['credit'])})
def stable_payload(p,e):return json.dumps({'plan':asdict(p),'eligibility':asdict(e)},sort_keys=True,separators=(',',':'))
def decode_plan(book,raw):
    try:
        d=json.loads(raw);p=d['plan'];r=w.Request(**p['request']);before=snapshot_doc(p['before']);e=eligibility_doc(d['eligibility'],r);actual=w.plan(book,r,before,e)
        w.need(stable_payload(actual,e)==raw,'persisted native plan or eligibility altered');return actual
    except (KeyError,TypeError,AttributeError) as exc:raise w.Refused('unreadable Workshop plan') from exc

def decode_saved(raw):
    d=json.loads(raw);return SavedCommit(w.Request(**d['request']),d['before_sha'],d['after_sha'],snapshot_doc(d['after']),d['native_player_save_sha'],d['same_file_inventory_and_progress'],d['same_file_nonce_marker'],d['durable_readback'])
def progress_sha(p):return w.digest(w.wire(p))

def validate_saved(p,proof):
    w.need(type(proof) is SavedCommit and proof.request==p.request and proof.before_sha==p.before_sha and proof.after_sha==p.after_sha and proof.after==p.after
           and w.snapsha(proof.after)==p.after_sha and w.hv(proof.native_player_save_sha) and proof.same_file_inventory_and_progress is True and proof.same_file_nonce_marker is True and proof.durable_readback is True,
           'exact same-file durable inventory, XP, practice and receipt readback absent or mismatched')

class Journal:
    def __init__(self,path,world,book,*,create=False):
        w.need(w.uid(world) and type(book) is w.Book,'exact world and Workshop book required');self.world=world;self.book=book;self.schema=CURRENT_SCHEMA if book.stage==w.SHELF_GEOMETRY else SCHEMA;path=Path(path).absolute();w.need(not path.is_symlink(),'no journal symlink')
        if create:
            fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        w.need(path.is_file() and path.stat().st_nlink==1,'exact private journal file required')
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
        try:
            self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
            if create:
                with self.tx():
                    self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,workshop TEXT,graph TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',(self.schema,world,book.workshop,book.graph))
                    self.db.execute('CREATE TABLE accounts(owner TEXT PRIMARY KEY,revision INTEGER,last_nonce TEXT,progress_sha TEXT)')
                    self.db.execute('CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,stage TEXT NOT NULL CHECK(stage IN ("PREPARED","STARTED","COMMITTED")),payload TEXT NOT NULL,proof TEXT)')
                    self.db.execute('CREATE UNIQUE INDEX owner_pending ON orders(owner) WHERE stage!="COMMITTED"')
                    self.db.execute('CREATE TABLE commercial_credits(nonce TEXT PRIMARY KEY,order_nonce TEXT UNIQUE NOT NULL)')
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
                try:os.fsync(fd)
                finally:os.close(fd)
            w.need(self.db.execute('SELECT schema,world,workshop,graph FROM meta').fetchall()==[(self.schema,world,book.workshop,book.graph)],'wrong Workshop journal world or recipe fingerprint')
        except BaseException:self.db.close();raise
    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:yield;self.db.execute('COMMIT')
        except BaseException:self.db.execute('ROLLBACK');raise
    def close(self):self.db.close()
    def head(self,owner):return self.db.execute('SELECT revision,last_nonce,progress_sha FROM accounts WHERE owner=?',(owner,)).fetchone()
    def enroll_fresh(self,host,owner):
        s=w.stable(host.snapshot,owner);w.need(type(s) is w.Snapshot and s.owner==owner and s.world==self.world and s.revision==0 and s.last_nonce is None and s.progress==w.Progress((0,)*3,(0,)*9,(0,)*3,()),'fresh native profile only; no legacy progress import')
        w.need(w.stable(host.fresh_enrollment_authorized,owner,s) is True,'native fresh enrollment authority absent')
        with self.tx():
            w.need(self.head(owner) is None,'already enrolled');self.db.execute('INSERT INTO accounts VALUES(?,?,?,?)',(owner,0,None,progress_sha(s.progress)))
    def prepare(self,host,request):
        w.need(request.world==self.world,'foreign world');before=w.stable(host.snapshot,request.owner);e=w.stable(host.eligibility,request,before);p=w.plan(self.book,request,before,e)
        with self.tx():
            w.need(self.head(request.owner)==(before.revision,before.last_nonce,progress_sha(before.progress)),'native save rollback or unsynchronized profession authority')
            w.need(not self.db.execute('SELECT 1 FROM orders WHERE nonce=?',(request.nonce,)).fetchone() and not self.db.execute('SELECT 1 FROM orders WHERE owner=? AND stage!="COMMITTED"',(request.owner,)).fetchone(),'replayed nonce or unresolved owner commit')
            if p.credit_nonce is not None:
                w.need(not self.db.execute('SELECT 1 FROM commercial_credits WHERE nonce=?',(p.credit_nonce,)).fetchone(),'commercial smelt credit already reserved/used')
                self.db.execute('INSERT INTO commercial_credits VALUES(?,?)',(p.credit_nonce,request.nonce))
            self.db.execute('INSERT INTO orders VALUES(?,?,"PREPARED",?,NULL)',(request.nonce,request.owner,stable_payload(p,e)))
        return p
    def invoke(self,host,request):
        with self.tx():
            row=self.db.execute('SELECT stage,payload FROM orders WHERE nonce=?',(request.nonce,)).fetchone();w.need(row is not None and row[0]=='PREPARED','native invocation can only occur once after durable prepare')
            p=decode_plan(self.book,row[1]);w.need(p.request==request,'wrong exact prepared request');self.db.execute('UPDATE orders SET stage="STARTED" WHERE nonce=?',(request.nonce,))
        # A server-thread write and file persistence must be implemented by
        # the separately qualified native host, never by this Python journal.
        host.commit_once(p)
        return self.recover(host,request)
    def recover(self,host,request):
        with self.tx():
            row=self.db.execute('SELECT stage,payload,proof FROM orders WHERE nonce=?',(request.nonce,)).fetchone();w.need(row is not None and row[0] in ('STARTED','COMMITTED'),'no started Workshop transaction')
            p=decode_plan(self.book,row[1]);w.need(p.request==request,'wrong exact recovery request')
            if row[0]=='COMMITTED':
                prior=decode_saved(row[2]);validate_saved(p,prior);return prior
        proof=w.stable(host.saved_commit,request);validate_saved(p,proof)
        with self.tx():
            row=self.db.execute('SELECT stage,proof FROM orders WHERE nonce=?',(request.nonce,)).fetchone()
            if row[0]=='COMMITTED':
                old=decode_saved(row[1]);validate_saved(p,old);w.need(old==proof,'conflicting committed native receipt');return old
            w.need(row[0]=='STARTED' and self.head(request.owner)==(p.before.revision,p.before.last_nonce,progress_sha(p.before.progress)),'native journal head changed before settle')
            self.db.execute('UPDATE accounts SET revision=?,last_nonce=?,progress_sha=? WHERE owner=?',(p.after.revision,p.after.last_nonce,progress_sha(p.after.progress),request.owner));self.db.execute('UPDATE orders SET stage="COMMITTED",proof=? WHERE nonce=?',(w.wire(proof),request.nonce))
        return proof
