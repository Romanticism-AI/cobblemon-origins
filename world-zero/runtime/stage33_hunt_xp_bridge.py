"""Shared XP owner lane for exact fifty native victory/actual saved profile receipt.
The starter's existing XP0/1/2/3 tutorial remains separate; no same-file write here."""
from pathlib import Path
import sys,json
from dataclasses import asdict
from hashlib import sha256
from hmac import digest,compare_digest
from uuid import UUID
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife'/'renewable_population'))
from fifty_hunt_xp import _XP,HeldXP,SignedCommitAuthority,projection_wire,serial
from hunt_progression import Profile,Projection
from stage33_owner_fence import OwnerFenceJournal,Plan,Settlement,DOMAIN,canonical,need,tick

class HuntXpBridge:
    def __init__(self,shared,local,key):
        need(type(shared) is OwnerFenceJournal and type(local) is _XP and isinstance(local.a,SignedCommitAuthority) and
             key==shared.keys['XP'] and key!=local.a.key and (shared.world,shared.deployment)==(str(local.x.scope.world),str(local.x.scope.deployment)),'exact XP and independent native save authority')
        self.shared,self.local,self.key=shared,local,key
        with local.x._tx() as tx:tx.execute('''CREATE TABLE IF NOT EXISTS fifty_xp_shared_proof(
            claim TEXT PRIMARY KEY REFERENCES fifty_xp_projection(claim),nonce TEXT NOT NULL UNIQUE,plan BLOB NOT NULL,
            receipt TEXT NOT NULL,tag TEXT NOT NULL,settlement BLOB NOT NULL,seal BLOB NOT NULL)''')
    def intent(self,h):return sha256(projection_wire(self.local.x.scope,h).encode('ascii')).hexdigest()
    def _plan(self,p,h):
        need(type(p) is Plan and p.valid() and p.lane=='XP' and type(h) is HeldXP and h.before.valid() and
             (p.world,p.deployment,p.owner,p.session,p.intent)==(str(self.local.x.scope.world),str(self.local.x.scope.deployment),str(h.before.owner),str(UUID(hex=h.session)),self.intent(h)) and
             h.owner==h.before.owner.hex,'wrong exact native XP intent')
    def _tag(self,p):return digest(self.key,DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
    def prepare(self,p,h,now):
        self._plan(p,h);return self.shared.reserve(p,self._tag(p),now)
    def dispatch(self,p,h,now):
        self._plan(p,h);actual=self.local.stage(h.slot,h.generation,h.before,UUID(hex=h.session))
        need(actual==h and h.state=='HELD','changed retained native profile')
        permit=self.shared.start(p,self._tag(p),now)
        try:need(self.local.a.review(self.local.x.scope,h.before,UUID(hex=h.session),h.terminal,h.slot,h.generation) is True,'original native profile not independently current and frozen')
        except BaseException:self.shared.quarantine(p);raise
        return permit
    def _proof(self,p,h,raw,tag,now):
        self._plan(p,h);need(tick(now) and now>=p.observed,'exact host-observed XP settlement time required')
        save=self.local.a.acknowledge(self.local.x.scope,h.claim,projection_wire(self.local.x.scope,h),(raw,tag))
        need(save is not None,'unverified atomic native XP save/mirror evidence')
        s=Settlement(p,sha256(b'origins/stage33-common-fifty-hunt-xp/1\0'+raw.encode('ascii')+bytes.fromhex(tag)).hexdigest(),save,now)
        return s,digest(self.key,DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256')
    def durable_matches(self,s):
        try:
            if type(s) is not Settlement or not s.valid() or s.plan.lane!='XP':return False
            with self.local.x._tx() as tx:
                r=tx.execute('''SELECT x.*,p.plan,p.receipt,p.tag,p.settlement,p.seal FROM fifty_xp_projection x
                    JOIN fifty_xp_shared_proof p ON x.claim=p.claim WHERE p.nonce=?''',(s.plan.nonce,)).fetchone()
                if r is None or (r['state'],r['save_digest'])!=('ACKNOWLEDGED',s.native_file):return False
                v=json.loads(r['before']);v['owner']=UUID(v['owner']);v['world']=UUID(v['world']);v['milestones']=tuple(v['milestones']);v['talents']=tuple(v['talents'])
                h=HeldXP(r['claim'],r['terminal'],r['slot'],r['generation'],r['owner'],r['session'],Profile(**v),Projection(**json.loads(r['projection'])),r['state'])
                _,g=self.local._terminal(tx,h.slot,h.generation);expected,seal=self._proof(s.plan,h,r['receipt'],r['tag'],s.settled_tick)
                return g['terminal_serial']==h.terminal and expected==s and r['plan']==canonical(s.plan.body()) and r['settlement']==canonical(s.body()) and compare_digest(r['seal'],seal)
        except (ValueError,RuntimeError,TypeError,KeyError):return False
    def accept(self,p,h,raw,tag,now):
        self._plan(p,h);current=self.shared.outstanding(p.owner)
        with self.local.x._tx() as tx:
            row=tx.execute('SELECT nonce,plan,receipt,tag,settlement,seal FROM fifty_xp_shared_proof WHERE claim=?',(h.claim,)).fetchone();prior=None if row is None else tuple(row)
        if prior is not None:now=json.loads(prior[4])['settledTick']
        s,seal=self._proof(p,h,raw,tag,now);proof=(p.nonce,canonical(p.body()),raw,tag,canonical(s.body()),seal)
        if current is not None:need(current[0]==p and current[1] in ('started','quarantined') and current[2]<=now,'wrong shared XP STARTED')
        else:need(prior is not None and self.durable_matches(s),'unknown closed XP operation')
        need(prior is None or prior==proof,'changed exact native XP acknowledgement')
        need(self.local.acknowledge(h,(raw,tag))=='ACKNOWLEDGED','native XP acknowledgement absent')
        with self.local.x._tx() as tx:
            row=tx.execute('SELECT nonce,plan,receipt,tag,settlement,seal FROM fifty_xp_shared_proof WHERE claim=?',(h.claim,)).fetchone()
            if row is None:tx.execute('INSERT INTO fifty_xp_shared_proof VALUES(?,?,?,?,?,?,?)',(h.claim,*proof))
            else:need(tuple(row)==proof,'immutable native XP acknowledgement conflict')
        need(self.durable_matches(s),'native XP terminal and profile proof not durable')
        result=self.shared.settle(s,seal);permit=self.shared.release_permit(p);need(permit is not None,'no shared signed XP release')
        return result,permit
