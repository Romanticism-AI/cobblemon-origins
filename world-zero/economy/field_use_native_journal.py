"""Current OFF field-use durable one-attempt coordinator."""
from contextlib import contextmanager
from dataclasses import dataclass,asdict
from pathlib import Path
import json,os,sqlite3
from typing import Protocol
import field_use_native_cas as x
import workshop_native_cas as w
from workshop_native_journal import snapshot_doc
from iceglass_commercial_miner import uid,need,stable,Refused
SCHEMA='origins/field-use-current-native-cas/1/31db'
@dataclass(frozen=True)
class Saved:
    request:x.Request;before_sha:str;after_sha:str;after:x.Snapshot;player_file_sha:str;same_file_inventory_wear_or_effect:bool;shared_owner_freeze_verified:bool;durable_readback:bool
class Host(Protocol):
    def snapshot(self,owner):...
    def fresh_enrollment_authorized(self,owner,snapshot):...
    def eligibility(self,request,before):...
    def commit_once(self,plan):...
    def saved(self,request):...
def snap(d):
    return x.Snapshot(snapshot_doc(d['inventory']),d['stage'],d['revision'],d['last_nonce'],tuple(x.Wear(**t) for t in d['wear']),d['speed_until'])
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'))
def payload(p,e):return canonical({'plan':asdict(p),'eligibility':asdict(e)})
def restore(book,raw):
    try:
        d=json.loads(raw);p=d['plan'];r=x.Request(**p['request']);e=d['eligibility'];e=x.Eligibility(**{**e,'request':r,'issued_tool':None if e['issued_tool'] is None else x.Wear(**e['issued_tool'])})
        actual=x.plan(book,r,snap(p['before']),e);need(payload(actual,e)==raw,'altered field-use plan');return actual
    except (KeyError,TypeError,ValueError) as e:raise Refused('unreadable field-use plan') from e
def saved_doc(raw):
    d=json.loads(raw);return Saved(x.Request(**d['request']),d['before_sha'],d['after_sha'],snap(d['after']),d['player_file_sha'],d['same_file_inventory_wear_or_effect'],d['shared_owner_freeze_verified'],d['durable_readback'])
def validate(p,receipt):
    need(type(receipt) is Saved and receipt.request==p.request and receipt.before_sha==p.before_sha and receipt.after_sha==p.after_sha and receipt.after==p.after and x.digest(receipt.after)==p.after_sha and w.hv(receipt.player_file_sha) and all(t is True for t in (receipt.same_file_inventory_wear_or_effect,receipt.shared_owner_freeze_verified,receipt.durable_readback)),'exact same player file inventory+wear/effect+nonce authority absent')
def state_hash(s):
    # Inventory and craft progression may evolve between field actions; native shared owner freeze covers every single transaction.
    return w.digest(canonical({'wear':[asdict(t) for t in s.wear],'speed_until':s.speed_until}))
class Journal:
    def __init__(self,path,world,book,*,create=False):
        need(uid(world) and type(book) is x.Book and book.book.stage==w.SHELF_GEOMETRY,'exact current field ledger required')
        self.world=world;self.book=book;path=Path(path).absolute();need(not path.is_symlink(),'no symlink ledger')
        if create:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        need(path.is_file() and path.stat().st_nlink==1,'exact private ledger file')
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
        try:
            self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
            if create:
                with self.tx():
                    self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,geometry TEXT,workshop TEXT)')
                    self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',(SCHEMA,world,w.SHELF_GEOMETRY,w.WORKSHOP))
                    self.db.execute('CREATE TABLE accounts(owner TEXT PRIMARY KEY,revision INTEGER,nonce TEXT,state TEXT)')
                    self.db.execute('CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,stage TEXT,payload TEXT,proof TEXT)')
                    self.db.execute('CREATE TABLE gathers(nonce TEXT PRIMARY KEY,owner TEXT,payload TEXT)')
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
                try:os.fsync(fd)
                finally:os.close(fd)
            need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,world,w.SHELF_GEOMETRY,w.WORKSHOP)],'foreign field ledger')
        except BaseException:self.db.close();raise
    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:yield;self.db.execute('COMMIT')
        except BaseException:self.db.execute('ROLLBACK');raise
    def close(self):self.db.close()
    def head(self,owner):return self.db.execute('SELECT revision,nonce,state FROM accounts WHERE owner=?',(owner,)).fetchone()
    def enroll(self,host,owner):
        s=stable(host.snapshot,owner);need(type(s) is x.Snapshot and s.inventory.owner==owner and s.inventory.world==self.world and s.stage==w.SHELF_GEOMETRY and s.revision==0 and s.last_nonce is None and stable(host.fresh_enrollment_authorized,owner,s) is True,'fresh independently authorized field state required')
        with self.tx():need(self.head(owner) is None,'existing field enrollment');self.db.execute('INSERT INTO accounts VALUES(?,?,?,?)',(owner,0,None,state_hash(s)))
    def prepare(self,host,request):
        need(request.world==self.world,'foreign field request');s=stable(host.snapshot,request.owner);e=stable(host.eligibility,request,s);p=x.plan(self.book,request,s,e)
        with self.tx():
            need(self.head(request.owner)==(s.revision,s.last_nonce,state_hash(s)),'unqualified field wear/effect head or rollback')
            need(not self.db.execute('SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND stage!="COMMITTED")',(request.nonce,request.owner)).fetchone() and not self.db.execute('SELECT 1 FROM gathers WHERE nonce=?',(request.nonce,)).fetchone(),'replay or unresolved field intent')
            self.db.execute('INSERT INTO orders VALUES(?,?,"PREPARED",?,NULL)',(request.nonce,request.owner,payload(p,e)))
        return p
    def invoke(self,host,request):
        with self.tx():
            row=self.db.execute('SELECT stage,payload FROM orders WHERE nonce=?',(request.nonce,)).fetchone();need(row is not None and row[0]=='PREPARED','field native one-attempt allowed only from prepared')
            p=restore(self.book,row[1]);need(p.request==request,'exact field request differs')
            self.db.execute('UPDATE orders SET stage="STARTED" WHERE nonce=?',(request.nonce,))
        host.commit_once(p);return self.recover(host,request)
    def recover(self,host,request):
        with self.tx():
            row=self.db.execute('SELECT stage,payload,proof FROM orders WHERE nonce=?',(request.nonce,)).fetchone();need(row is not None and row[0] in ('STARTED','COMMITTED'),'no started field operation')
            p=restore(self.book,row[1]);need(p.request==request,'exact field request differs')
            if row[0]=='COMMITTED':proof=saved_doc(row[2]);validate(p,proof);return proof
        proof=stable(host.saved,request);validate(p,proof)
        with self.tx():
            row=self.db.execute('SELECT stage,proof FROM orders WHERE nonce=?',(request.nonce,)).fetchone()
            if row[0]=='COMMITTED':
                old=saved_doc(row[1]);validate(p,old);need(old==proof,'conflicting durable field proof');return old
            b=p.before;need(row[0]=='STARTED' and self.head(request.owner)==(b.revision,b.last_nonce,state_hash(b)),'field authority head changed')
            self.db.execute('UPDATE accounts SET revision=?,nonce=?,state=? WHERE owner=?',(p.after.revision,p.after.last_nonce,state_hash(p.after),request.owner));self.db.execute('UPDATE orders SET stage="COMMITTED",proof=? WHERE nonce=?',(canonical(asdict(proof)),request.nonce))
        return proof

    def record_native_gather(self,book,receipt):
        # Called only after independent authoritative current gathering commit
        # and same-file readback, under the shared owner/node fence.
        import field_gather_wear as gathering
        need(book.field is self.book,'foreign field source')
        r=gathering.validate(book,receipt);need(r.world==self.world,'foreign native gather')
        with self.tx():
            need(not self.db.execute('SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND stage!="COMMITTED")',(r.nonce,r.owner)).fetchone(),'unresolved or replayed field operation')
            old=self.db.execute('SELECT payload FROM gathers WHERE nonce=?',(r.nonce,)).fetchone();encoded=canonical(asdict(r))
            if old is not None:need(old==(encoded,),'changed repeated native gathering proof');return r
            a,b=r.before,r.after
            need(self.head(r.owner)==(a.revision,a.last_nonce,state_hash(a)),'native gather wear head differs or rolled back')
            self.db.execute('INSERT INTO gathers VALUES(?,?,?)',(r.nonce,r.owner,encoded))
            self.db.execute('UPDATE accounts SET revision=?,nonce=?,state=? WHERE owner=?',(b.revision,b.last_nonce,state_hash(b),r.owner))
            return r
