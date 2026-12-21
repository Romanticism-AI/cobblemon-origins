"""Read-only join of exact current Workshop mailbox and independent native trigger callback."""
from dataclasses import dataclass,asdict
from pathlib import Path
import sqlite3,os,json
from contextlib import contextmanager
from uuid import UUID,uuid5
from typing import Protocol
import workshop_native_cas as craft
import field_use_native_cas as field
from iceglass_commercial_miner import uid,integer,need,stable,SHELF_GEOMETRY
BRIDGE='c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6'
NAMESPACE=UUID('dc2e3c1b-b245-4581-9899-4cb0c78de56f')
@dataclass(frozen=True)
class Mailbox:
    owner:str;stage:str;bridge:str;profile:int;realm:str;code:int;observed_tick:int;leave_count:int
@dataclass(frozen=True)
class Callback:
    event:str;owner:str;world:str;session:str;profile:int;realm:str;code:int;tick:int;leave_count:int;kind:str;authenticated:bool;grounded:bool;accepted:bool
@dataclass(frozen=True)
class Submitted:
    nonce:str;kind:str;plan:object
class Host(Protocol):
    def mailbox(self,owner):...
    def independent_callback(self,mailbox):...
    def verified_current_scope(self,mailbox,callback):...
def orders(book):
    out={}
    for (key,q),r in book.recipes.items():
        out[r.code+q]=(r.realm,key,q,'craft')
        if key in field.ACTIVE:out[{'frostiron_brace':70,'reedlock_poultice':80,'cistern_fitting':90}[key]+q]=(r.realm,key,q,'field')
    need(len(out)==24,'exact native input roster changed');return out
def join(host,owner,world,book):
    need(book.stage==SHELF_GEOMETRY and uid(owner) and uid(world),'exact current Workshop authority required')
    m=stable(host.mailbox,owner);need(type(m) is Mailbox and m.owner==owner and m.stage==SHELF_GEOMETRY and m.bridge==BRIDGE and integer(m.profile,1) and integer(m.code,1,93) and integer(m.observed_tick,0,2147483000) and integer(m.leave_count,0,2147483000),'invalid exact current native mailbox')
    order=orders(book).get(m.code);need(order is not None and order[0]==m.realm,'foreign native order/realm')
    c=stable(host.independent_callback,m)
    need(type(c) is Callback and all(uid(v) for v in (c.event,c.owner,c.world,c.session)) and (c.owner,c.world,c.profile,c.realm,c.code,c.leave_count)==(owner,world,m.profile,m.realm,m.code,m.leave_count) and c.kind=='plain_owfn_input_trigger' and integer(c.tick,max(0,m.observed_tick-1),m.observed_tick) and all(v is True for v in (c.authenticated,c.grounded,c.accepted)) and stable(host.verified_current_scope,m,c) is True,'missing independent exact accepted native current callback')
    nonce=str(uuid5(NAMESPACE,'/'.join((SHELF_GEOMETRY,world,c.session,owner,c.event))))
    _,key,q,kind=order
    req=(craft.Request if kind=='craft' else field.Request)(nonce,owner,world,c.session,m.observed_tick,key,q)
    return kind,req

class IngressFence:
    "Durable disjoint craft/field nonce fence; no second dispatch on uncertainty."
    def __init__(self,path,world,*,create=False):
        need(uid(world),'exact ingress world');self.world=world;path=Path(path).absolute();need(not path.is_symlink(),'no ingress symlink')
        if create:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        need(path.is_file() and path.stat().st_nlink==1,'exact ingress ledger')
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
        try:
            self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
            if create:
                with self.tx():
                    self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,stage TEXT,bridge TEXT)')
                    self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',('origins/current-workshop-ingress/1',world,SHELF_GEOMETRY,BRIDGE))
                    self.db.execute('CREATE TABLE events(nonce TEXT PRIMARY KEY,owner TEXT,kind TEXT,payload TEXT)')
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
                try:os.fsync(fd)
                finally:os.close(fd)
            need(self.db.execute('SELECT * FROM meta').fetchall()==[('origins/current-workshop-ingress/1',world,SHELF_GEOMETRY,BRIDGE)],'foreign ingress stage')
        except BaseException:self.db.close();raise
    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:yield;self.db.execute('COMMIT')
        except BaseException:self.db.execute('ROLLBACK');raise
    def reserve(self,kind,request):
        need(kind in ('craft','field') and type(request) is (craft.Request if kind=='craft' else field.Request) and request.world==self.world,'foreign ingress request')
        with self.tx():
            need(not self.db.execute('SELECT 1 FROM events WHERE nonce=?',(request.nonce,)).fetchone(),'native event already submitted or uncertain; no redispatch across ledgers')
            self.db.execute('INSERT INTO events VALUES(?,?,?,?)',(request.nonce,request.owner,kind,json.dumps(asdict(request),sort_keys=True,separators=(',',':'))))
    def close(self):self.db.close()

def dispatch(craft_journal,field_journal,fence,host,owner):
    need(type(fence) is IngressFence and craft_journal.world==field_journal.world==fence.world and field_journal.book.book is craft_journal.book,'exact current shared journal scope required')
    kind,request=join(host,owner,craft_journal.world,craft_journal.book)
    fence.reserve(kind,request)
    # Each prepare independently validates exact native eligibility/current freeze.
    # No acknowledgement or pending score cleared here, and no native mutation.
    plan=(craft_journal if kind=='craft' else field_journal).prepare(host,request)
    return Submitted(request.nonce,kind,plan)
