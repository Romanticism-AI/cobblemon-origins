"""Private one-unit physical drop deposit intent; only an exact native debit receipt adds vault custody."""
from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
from pathlib import Path
import re
from sqlite3 import IntegrityError
from uuid import UUID

from canonical_drop_outbox import Conflict, Plan
from canonical_drop_redemption import _Redemptions

INDEX='15eaa3deaddef866535056cbfb053cef0416150b18f74338d1296044289aa52f'
DOMAIN='ORIGINS-OWNER-VAULT-DEBIT-V1'
HEX=re.compile(r'[a-f0-9]{64}')
ITEM=re.compile(r'origins:drop_[a-z0-9_]{1,57}')
MAX=2**63-2

def _uuid(v):return type(v) is UUID and v.int!=0
def _hex(v):return type(v) is str and HEX.fullmatch(v) is not None
def _decimal(s,lo,hi):
    if re.fullmatch(r'0|[1-9][0-9]{0,18}',s) is None:raise ValueError('noncanonical deposit integer')
    v=int(s)
    if not lo<=v<=hi:raise ValueError('deposit integer outside exact bound')
    return v
def _id(s):
    u=UUID(s)
    if not u.int or str(u)!=s:raise ValueError('invalid native deposit UUID')
    return u

def _policy(item):
    return sha256(('origins/owner-vault-deposit-policy/v1\0'+INDEX+'\0'+item).encode('ascii')).hexdigest()

def _claim(scope):
    return sha256(b'origins/owner-vault-deposit-claim/v1\0'+scope.world.bytes+scope.owner.bytes+scope.request.bytes).hexdigest()

class _Index:
    def __init__(self,raw):
        if type(raw) is not bytes or not 1<=len(raw)<=150_000 or sha256(raw).hexdigest()!=INDEX:
            raise ValueError('exact existing canonical descriptor index required')
        val=json.loads(raw)
        if val['schema']!='origins/drop-capacity-preflight/1' or len(val['items'])!=136:
            raise ValueError('unexpected canonical deposit descriptor index')
        self.items=val['items']
    def fingerprint(self,item):
        if type(item) is not str or ITEM.fullmatch(item) is None or item not in self.items:
            raise ValueError('unreviewed canonical deposited item')
        return sha256(json.dumps(self.items[item],sort_keys=True,separators=(',',':'),
                    ensure_ascii=False,allow_nan=False).encode()).hexdigest()

@dataclass(frozen=True)
class Scope:
    world:UUID
    owner:UUID
    session:UUID
    request:UUID
    item:str
    slot:int
    old_count:int
    fingerprint:str
    before_generation:int
    before_digest:str

@dataclass(frozen=True)
class VerifiedDebit:
    scope:Scope
    next_generation:int
    primary_digest:str
    receipt_digest:str

def _valid(s,index):
    if (type(s) is not Scope or any(not _uuid(x) for x in (s.world,s.owner,s.session,s.request))
            or len({s.world,s.owner,s.session,s.request})!=4
            or type(s.slot) is not int or not 0<=s.slot<36
            or type(s.old_count) is not int or not 1<=s.old_count<=64
            or type(s.before_generation) is not int or not 0<=s.before_generation<=MAX
            or not _hex(s.before_digest) or not _hex(s.fingerprint)
            or index.fingerprint(s.item)!=s.fingerprint):
        raise ValueError('unreviewed exact native deposit scope')

def _read_receipt(raw,key,index):
    if (type(raw) is not bytes or not 1<=len(raw)<=1024 or not raw.endswith(b'\n') or raw.count(b'\n')!=1
            or type(key) is not bytes or len(key)!=32):
        raise ValueError('invalid native debit envelope')
    body,sep,tag=raw[:-1].rpartition(b'\t')
    if not sep or not re.fullmatch(rb'[a-f0-9]{64}',tag) or not hmac.compare_digest(hmac.digest(key,body,'sha256').hex().encode(),tag):
        raise ValueError('untrusted native debit envelope')
    row=body.decode('ascii').split('\t')
    if len(row)!=14 or row[0]!=DOMAIN:raise ValueError('wrong exact native debit schema')
    scope=Scope(*(_id(v) for v in row[1:5]),row[5],_decimal(row[6],0,35),_decimal(row[7],1,64),
                row[9],_decimal(row[10],0,MAX),row[11])
    _valid(scope,index)
    if _decimal(row[8],0,63)!=scope.old_count-1 or _decimal(row[12],1,MAX+1)!=scope.before_generation+1 or not _hex(row[13]) or row[13]==scope.before_digest:
        raise ValueError('not one exact consecutive debit-only native primary commit')
    return VerifiedDebit(scope,scope.before_generation+1,row[13],sha256(raw).hexdigest())

def open_physical_drop_deposits(path:Path,world:UUID,index:bytes):
    raise PermissionError('physical deposit native debit host is not active')

class _PhysicalDeposits(_Redemptions):
    """In the same authoritative mailbox/vault DB. Independently authenticated scope and
    native atomic primary writer remain a future host responsibility."""
    def __init__(self,path:Path,world:UUID,index:bytes):
        self.index=_Index(index) # refuse before touching DB
        super().__init__(path,world)
        try:
            with self._transaction(write=True):
                self.db.execute('''CREATE TABLE IF NOT EXISTS drop_physical_deposits(
                    request TEXT PRIMARY KEY,owner TEXT NOT NULL,scope TEXT NOT NULL,
                    before_generation INTEGER NOT NULL,before_digest TEXT NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('P','D','S','X')),
                    claim TEXT UNIQUE,receipt_digest TEXT UNIQUE,next_generation INTEGER,primary_digest TEXT,
                    UNIQUE(owner,next_generation),UNIQUE(owner,primary_digest),
                    CHECK((state='S')=(claim IS NOT NULL AND receipt_digest IS NOT NULL AND next_generation IS NOT NULL AND primary_digest IS NOT NULL))
                )''')
                self.db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS drop_deposit_one_active_owner
                                ON drop_physical_deposits(owner) WHERE state IN ('P','D')""")
                self.db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS drop_deposit_before_generation
                    ON drop_physical_deposits(owner,before_generation) WHERE state IN ('P','D','S')""")
                self.db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS drop_deposit_before_digest
                    ON drop_physical_deposits(owner,before_digest) WHERE state IN ('P','D','S')""")
        except BaseException:self.close();raise

    def _scope_bytes(self,s):
        _valid(s,self.index)
        if s.world!=self.world:raise Conflict('deposit belongs to another world')
        if self.db.execute('SELECT world FROM redemption_world WHERE singleton=1').fetchone()!=(self.world.hex,):
            raise Conflict('mailbox world changed')
        return json.dumps([str(s.world),str(s.owner),str(s.session),str(s.request),s.item,s.slot,s.old_count,
                         s.fingerprint,s.before_generation,s.before_digest],separators=(',',':'))

    def begin_deposit(self,scope:Scope)->str:
        """Immutable intent only; never authorizes a debit or adds an item."""
        with self._transaction(write=True):
            exact=self._scope_bytes(scope)
            old=self.db.execute('SELECT scope,state FROM drop_physical_deposits WHERE request=?',(scope.request.hex,)).fetchone()
            if old is not None:
                if old[0]!=exact:raise Conflict('deposit request cannot be rebound')
                return old[1]
            try:self.db.execute('INSERT INTO drop_physical_deposits(request,owner,scope,before_generation,before_digest,state) VALUES(?,?,?,?,?,\'P\')',
                                (scope.request.hex,scope.owner.hex,exact,scope.before_generation,scope.before_digest))
            except IntegrityError as exc:raise Conflict('owner or primary generation already reserved') from exc
            return 'P'

    def cancel_prepared_deposit(self,scope:Scope)->bool:
        """Only a never-dispatched P can cancel; nonce remains spent, no debit or custody."""
        with self._transaction(write=True):
            exact=self._scope_bytes(scope)
            old=self.db.execute('SELECT scope,state FROM drop_physical_deposits WHERE request=?',(scope.request.hex,)).fetchone()
            if old is None or old[0]!=exact:raise Conflict('no exact prepared deposit')
            if old[1]=='X':return False
            if old[1]!='P':raise Conflict('dispatched or credited native debit cannot be cancelled')
            if self.db.execute("UPDATE drop_physical_deposits SET state='X' WHERE request=? AND state='P'",
                               (scope.request.hex,)).rowcount!=1:raise Conflict('prepared deposit changed')
            return True

    def dispatch_debit_once(self,same_current_scope:Scope)->bool:
        """Future native host must still hold a same-call exact native preflight.
        Return True only once before a potential native debit. A D row after
        timeout or restart never authorizes re-dispatch.
        """
        with self._transaction(write=True):
            exact=self._scope_bytes(same_current_scope)
            row=self.db.execute('SELECT scope,state FROM drop_physical_deposits WHERE request=?',
                                (same_current_scope.request.hex,)).fetchone()
            if row is None or row[0]!=exact:raise Conflict('no exact current deposit intent')
            if row[1]!='P':return False
            return self.db.execute("UPDATE drop_physical_deposits SET state='D' WHERE request=? AND state='P'",
                                  (same_current_scope.request.hex,)).rowcount==1

    def reconcile_debit(self,raw:bytes,private_key:bytes)->str:
        """Accept one exact signed debit-only primary receipt; vault custody and S commit atomically.
        No writer runs here. A missing or ambiguous debit remains D, not an item or retry.
        """
        proof=_read_receipt(raw,private_key,self.index);s=proof.scope
        claim=_claim(s);plan=Plan(claim,s.owner,_policy(s.item),((s.item,1),))
        payload=plan.payload();digest=sha256(payload).hexdigest()
        with self._transaction(write=True):
            exact=self._scope_bytes(s)
            row=self.db.execute('SELECT scope,state,claim,receipt_digest,next_generation,primary_digest FROM drop_physical_deposits WHERE request=?',
                                (s.request.hex,)).fetchone()
            if row is None or row[0]!=exact:raise Conflict('deposit receipt does not match exact durable intent')
            if row[1]=='S':
                if row[2:]!=(claim,proof.receipt_digest,proof.next_generation,proof.primary_digest):
                    raise Conflict('deposit receipt replay differs')
                receipt=self._existing(claim)
                if receipt is None or receipt.digest!=digest or receipt.recipient!=s.owner or self._vault_state(self._expected(claim,s.owner)) is None:
                    raise Conflict('stored deposited entitlement missing or changed')
                return claim
            if row[1]!='D' or row[2:]!=(None,None,None,None):raise Conflict('native debit was not dispatched or state is inconsistent')
            if self._existing(claim) is not None:raise Conflict('preexisting deposit claim cannot be adopted')
            try:
                self.db.execute('INSERT INTO drop_receipts VALUES(?,?,?,?)',(claim,s.owner.hex,digest,payload))
                self.db.execute('INSERT INTO drop_entitlements VALUES(?,?,1)',(claim,s.item))
                self.db.execute('INSERT INTO drop_vault_claims VALUES(?,?,?,?,0)',(claim,s.owner.hex,s.world.hex,digest))
                changed=self.db.execute("""UPDATE drop_physical_deposits SET state='S',claim=?,receipt_digest=?,next_generation=?,primary_digest=?
                    WHERE request=? AND state='D'""",(claim,proof.receipt_digest,proof.next_generation,proof.primary_digest,s.request.hex)).rowcount
                if changed!=1:raise Conflict('exact debit reservation changed')
            except IntegrityError as exc:raise Conflict('deposit claim or primary marker reused') from exc
            return claim

def _rebuild_existing_index_for_offline_test(raw:bytes)->bytes:
    """Reproduce the pre-existing exact policy bytes for tests, not a new runtime audit.
    Already pinned index hash must match; no alternate catalog/runtime is accepted.
    """
    from canonical_drop_tables import compile_tables
    from canonical_drop_pipeline import _policy_from_catalog
    from drop_item_registry import _descriptor,canonical,RUNTIME_PIN
    profiles=compile_tables(raw);items={};policies={}
    for native,p in sorted(profiles.items()):
        if not p.drops:continue
        pairs=[]
        for d in p.drops:
            row=_descriptor(p.family,d.name,d.category,False)
            items[row.identity]=row.native_stack();pairs.append((d.name,row.identity))
        mapping,digest=_policy_from_catalog(raw,native,tuple(pairs)).exact_mapping()
        policies[digest]=dict(species=native,identities=sorted(mapping.values()))
    result=canonical(dict(schema='origins/drop-capacity-preflight/1',catalog=sha256(raw).hexdigest(),runtime=RUNTIME_PIN,
                          items=items,policies=policies))+b'\n'
    _Index(result) # refuse unless byte exact prior published index
    return result
