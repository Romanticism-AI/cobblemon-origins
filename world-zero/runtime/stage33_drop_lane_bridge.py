"""Actual native fifty-drop writer receipt joined to shared DROP owner exclusion.
Unregistered source, exact old Stage33 scope only: no migration, rate or gameplay grant."""
from pathlib import Path
import sys
from dataclasses import asdict
from hashlib import sha256
from hmac import compare_digest,digest
from uuid import UUID
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife'/'renewable_population'))
from fifty_drop_grant_journal import _Journal,Attempt,SignedSaveAuthority,wire_prefix
from reward_outbox import encoded
from stage33_owner_fence import OwnerFenceJournal,Plan,Settlement,DOMAIN,canonical,need,Refused,tick

class DropBridge:
    def __init__(self,shared,journal,key):
        need(type(shared) is OwnerFenceJournal and type(journal) is _Journal and isinstance(journal.a,SignedSaveAuthority) and
             key==shared.keys['DROP'] and key!=journal.a.key and (shared.world,shared.deployment)==(str(journal.x.scope.world),str(journal.x.scope.deployment)),'separate native-save and DROP lane keys, exact world')
        self.shared,self.journal,self.key=shared,journal,key
        with journal.m._transaction(write=True):
            journal.m.db.execute('''CREATE TABLE IF NOT EXISTS fifty_drop_shared_proof(
                claim TEXT PRIMARY KEY REFERENCES fifty_grant_attempt(claim),nonce TEXT UNIQUE NOT NULL,
                plan BLOB NOT NULL,receipt TEXT NOT NULL,tag TEXT NOT NULL,settlement BLOB NOT NULL,seal BLOB NOT NULL)''')
    @staticmethod
    def intent(a):return sha256(wire_prefix(a).encode('ascii')).hexdigest()
    def _plan(self,p,a):
        need(type(p) is Plan and p.valid() and p.lane=='DROP' and type(a) is Attempt and a.scope==self.journal.x.scope.fields() and
             (p.world,p.deployment,p.owner,p.session,p.intent)==(str(UUID(hex=a.scope['world'])),str(UUID(hex=a.scope['deployment'])),str(UUID(hex=a.owner)),str(UUID(hex=a.session)),self.intent(a)),'wrong exact common DROP scope or intent')
    def _tag(self,p):return digest(self.key,DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
    def prepare(self,p,a,now):
        self._plan(p,a);return self.shared.reserve(p,self._tag(p),now)
    def dispatch(self,p,a,now):
        self._plan(p,a)
        args=(a.slot,a.generation,UUID(hex=a.owner),UUID(hex=a.session),a.placements,a.inventoryBefore,a.inventoryAfter,a.revision,a.selected)
        need(self.journal.propose(*args)==a,'exact mailbox entitlement or capacity plan changed')
        permit=self.shared.start(p,self._tag(p),now)
        try:
            actual,state=self.journal.start(*args);need(actual==a and state=='STARTED','native exact drop start absent')
        except BaseException:self.shared.quarantine(p);raise
        return permit
    def _proof(self,p,a,raw,tag,now):
        self._plan(p,a);need(tick(now) and now>=p.observed,'exact host-observed settlement time required')
        file=self.journal.a.commit(self.journal.x.scope,a,(raw,tag));need(file is not None,'unverified native same-file drop receipt')
        s=Settlement(p,sha256(b'origins/stage33-common-fifty-drop/1\0'+raw.encode('ascii')+bytes.fromhex(tag)).hexdigest(),file,now)
        seal=digest(self.key,DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256')
        return s,seal
    def durable_matches(self,s):
        try:
            if type(s) is not Settlement or not s.valid() or s.plan.lane!='DROP':return False
            with self.journal.m._transaction():
                row=self.journal.m.db.execute('''SELECT a.payload,a.state,a.save_digest,p.plan,p.receipt,p.tag,p.settlement,p.seal
                    FROM fifty_grant_attempt a JOIN fifty_drop_shared_proof p ON a.claim=p.claim WHERE p.nonce=?''',(s.plan.nonce,)).fetchone()
                if row is None or row[1:3]!=('COMMITTED',s.native_file):return False
                from json import loads
                from fifty_drop_grant_journal import Placement
                d=loads(row[0]);d['placements']=tuple(Placement(**x) for x in d['placements']);a=Attempt(**d)
                expected,seal=self._proof(s.plan,a,row[4],row[5],s.settled_tick)
                exact=self.journal.m._expected(a.claim,UUID(hex=a.owner));state=self.journal.m._state(exact)
                return expected==s and row[3]==canonical(s.plan.body()) and row[6]==canonical(s.body()) and compare_digest(row[7],seal) and state is not None and state[3]==s.native_file and exact.key==a.intent
        except (ValueError,RuntimeError,TypeError,KeyError):return False
    def accept(self,p,a,raw,tag,now):
        self._plan(p,a);current=self.shared.outstanding(p.owner)
        with self.journal.m._transaction():
            prior=self.journal.m.db.execute('SELECT nonce,plan,receipt,tag,settlement,seal FROM fifty_drop_shared_proof WHERE claim=?',(a.claim,)).fetchone()
        if prior is not None:
            from json import loads
            saved=loads(prior[4]);now=saved['settledTick']
        s,seal=self._proof(p,a,raw,tag,now)
        if current is not None:need(current[0]==p and current[1] in ('started','quarantined') and current[2]<=now,'wrong shared DROP STARTED')
        else:need(prior is not None and self.durable_matches(s),'unknown closed drop operation')
        proof=(p.nonce,canonical(p.body()),raw,tag,canonical(s.body()),seal)
        need(prior is None or prior==proof,'changed exact native DROP acknowledgement')
        receipt=self.journal.acknowledge(a,(raw,tag));need(receipt.save_commit_digest==s.native_file,'exact native drop save mismatch')
        with self.journal.m._transaction(write=True):
            retained=self.journal.m.db.execute('SELECT nonce,plan,receipt,tag,settlement,seal FROM fifty_drop_shared_proof WHERE claim=?',(a.claim,)).fetchone()
            if retained is None:self.journal.m.db.execute('INSERT INTO fifty_drop_shared_proof VALUES(?,?,?,?,?,?,?)',(a.claim,*proof))
            else:need(retained==proof,'immutable native acknowledgement conflict')
        need(self.durable_matches(s),'native grant not durably retained')
        result=self.shared.settle(s,seal);permit=self.shared.release_permit(p);need(permit is not None,'no shared signed release')
        return result,permit
