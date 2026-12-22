"""Stage33 exact inventory redemption journal, no active writer or native key.
Native inventory snapshot/prepared placement and same-file marker are independently
reviewed. One unresolved attempt per owner; no retries or partial grant on uncertainty."""
from dataclasses import dataclass,asdict
from hashlib import sha256
from uuid import UUID
import hmac,json,re,sqlite3
from cadence import require,Refused,Conflict
from fifty_scope import FiftyPopulation
from mailbox_bridge import _Bridge
from reward_outbox import encoded
from canonical_drop_redemption import NativeCommit
DOMAIN='ORIGINS/FIFTY-DROP-GRANT/1'
def hx(x):return type(x) is str and re.fullmatch(r'[0-9a-f]{64}',x) is not None and x!='0'*64
@dataclass(frozen=True)
class Placement:
    item:str;slot:int;prior:int;after:int
@dataclass(frozen=True)
class Attempt:
    scope:dict;claim:str;intent:str;entitlement:str;owner:str;session:str;slot:str;generation:int;terminal:str;policy:str;placements:tuple;inventoryBefore:str;inventoryAfter:str;revision:int;selected:int
class GrantAuthority:
    def prepare(self,scope,attempt):return False
    def commit(self,scope,attempt,opaque):return None
class SignedSaveAuthority(GrantAuthority):
    def __init__(self,key):require(type(key) is bytes and len(key)==32 and any(key),'independent nondefault save commit key');self.key=key
    def commit(self,scope,attempt,opaque):
        if type(opaque) is not tuple or len(opaque)!=2:return None
        raw,tag=opaque
        if type(raw) is not str or type(tag) is not str or not hx(tag):return None
        expected=wire_prefix(attempt)+'|'
        if not raw.startswith(expected):return None
        save=raw[len(expected):]
        if not hx(save):return None
        try:return save if hmac.compare_digest(hmac.digest(self.key,raw.encode('ascii'),'sha256').hex(),tag) else None
        except UnicodeError:return None

def wire_prefix(a):
    placements=','.join(f'{x.item}:{x.slot}:{x.prior}:{x.after}' for x in a.placements)
    return '|'.join(map(str,[DOMAIN,a.scope['archive'],a.scope['stage'],a.scope['packset'],a.scope['policy'],a.scope['deployment'],a.scope['world'],a.claim,a.intent,a.entitlement,a.owner,a.session,a.slot,a.generation,a.terminal,a.policy,placements,a.inventoryBefore,a.inventoryAfter,a.revision,a.selected]))
def open_live(*args,**kwargs):raise PermissionError('no actual stage33 native inventory grant host registered')
class _Journal:
    def __init__(self,bridge,authority):
        require(type(bridge) is _Bridge and type(bridge.ledger) is FiftyPopulation and isinstance(authority,GrantAuthority),'independent exact stage33 mailbox and grant authority')
        self.bridge=bridge;self.m=bridge.mailbox;self.x=bridge.ledger;self.a=authority
        with self.m._transaction(write=True):
            self.m.db.execute('''CREATE TABLE IF NOT EXISTS fifty_grant_attempt(claim TEXT PRIMARY KEY REFERENCES drop_receipts(claim),intent TEXT UNIQUE NOT NULL,owner TEXT NOT NULL,
                payload TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('STARTED','COMMITTED')),save_digest TEXT UNIQUE)''')
            self.m.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS fifty_one_live_grant ON fifty_grant_attempt(owner) WHERE state='STARTED'")
    def propose(self,slot,generation,owner,session,placements,before,after,revision,selected):
        require(type(owner) is UUID and owner.int!=0 and type(session) is UUID and session.int!=0 and owner!=session and hx(before) and hx(after) and before!=after and type(revision) is int and revision>=0 and type(placements) is tuple and 1<=len(placements)<=2,'exact authenticated inventory plan')
        held=self.bridge.outbox.stage(slot,generation);require(held.recipient==owner.hex,'claim belongs to another actor')
        delivered=self.bridge.stage(slot,generation);require(delivered.state=='MAILBOX_STAGED','empty or unconfirmed entitlement')
        with self.m._transaction():
            intent=self.m._expected(held.claim,owner);self.m._require_mode(intent,False);items=self.m._items(intent)
        require(all(type(x) is Placement and type(x.slot) is int and 0<=x.slot<36 and type(x.prior) is int and 0<=x.prior<64 and type(x.after) is int and x.after==x.prior+1 for x in placements) and len({x.slot for x in placements})==len(placements) and tuple((x.item,1) for x in placements)==items,'not exact complete two-row native placement')
        require(type(selected) is int and 0<=selected<9,'exact selected native hotbar slot')
        return Attempt(self.x.scope.fields(),held.claim,intent.key,intent.entitlement_digest,owner.hex,session.hex,slot,generation,held.terminal_serial,held.policy,placements,before,after,revision,selected)
    def start(self,slot,generation,owner,session,placements,before,after,revision,selected):
        a=self.propose(slot,generation,owner,session,placements,before,after,revision,selected);payload=encoded(asdict(a))
        with self.m._transaction():
            intent=self.m._expected(a.claim,owner);self.m._require_mode(intent,False);items=self.m._items(intent)
        held_claim=a.claim
        with self.m._transaction():
            old=self.m.db.execute('SELECT payload,state FROM fifty_grant_attempt WHERE claim=?',(a.claim,)).fetchone()
            if old is not None:require(old[0]==payload,'cannot replace unresolved native placement or session');return a,old[1]
        p=self.m.prepare(held_claim,owner);require(p is not None and p.intent==intent and p.items==items,'exact immutable redemption not pending')
        try:ok=self.a.prepare(self.x.scope,a)
        except Exception as e:raise Refused('independent native inventory freeze unavailable') from e
        require(ok is True,'native frozen exact capacity and intent proof required')
        with self.m._transaction(write=True):
            exact=self.m._expected(a.claim,owner);self.m._require_mode(exact,False);state=self.m._state(exact)
            require(exact.key==a.intent and state is not None and state[3] is None,'native redemption changed')
            old=self.m.db.execute('SELECT payload,state FROM fifty_grant_attempt WHERE claim=?',(a.claim,)).fetchone()
            if old is not None:require(old[0]==payload,'native attempt changed');return a,old[1]
            try:self.m.db.execute('INSERT INTO fifty_grant_attempt VALUES(?,?,?,?,?,NULL)',(a.claim,a.intent,a.owner,payload,'STARTED'))
            except sqlite3.IntegrityError as e:raise Conflict('unresolved native grant for owner') from e
        return a,'STARTED'
    def acknowledge(self,attempt,opaque):
        require(type(attempt) is Attempt and attempt.scope==self.x.scope.fields(),'wrong exact stage33 grant attempt')
        try:save=self.a.commit(self.x.scope,attempt,opaque)
        except Exception as e:raise Refused('native same-file acknowledgement unavailable') from e
        require(hx(save),'independently verified atomic native inventory save required')
        a=attempt;owner=UUID(hex=a.owner);payload=encoded(asdict(a))
        with self.m._transaction(write=True):
            row=self.m.db.execute('SELECT intent,owner,payload,state,save_digest FROM fifty_grant_attempt WHERE claim=?',(a.claim,)).fetchone()
            require(row is not None and row[:3]==(a.intent,a.owner,payload),'changed original native attempt')
            exact=self.m._expected(a.claim,owner);self.m._require_mode(exact,False);d=self.m._state(exact);require(exact.key==a.intent and exact.entitlement_digest==a.entitlement and d is not None,'native mailbox intent changed')
            if row[3]=='COMMITTED':require(row[4]==save and d[3]==save,'conflicting durable native proof');return NativeCommit(exact,save)
            require(row[3]=='STARTED' and row[4] is None and d[3] is None,'unexpected same-file grant state')
            try:self.m.db.execute('UPDATE drop_redemptions SET save_commit_digest=? WHERE claim=? AND save_commit_digest IS NULL',(save,a.claim));self.m.db.execute("UPDATE fifty_grant_attempt SET state='COMMITTED',save_digest=? WHERE claim=? AND state='STARTED'",(save,a.claim))
            except sqlite3.IntegrityError as e:raise Conflict('save marker reused by different intent') from e
            return NativeCommit(exact,save)
