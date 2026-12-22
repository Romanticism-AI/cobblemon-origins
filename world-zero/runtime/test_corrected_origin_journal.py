import tempfile,unittest
from pathlib import Path
from uuid import UUID
from hmac import digest
from corrected_owner_fence import *
from corrected_origin_journal import *

def uid(n):return str(UUID(int=n))
class Host:
    def current_authenticated(self,p,now):return True
    def exclusive_native_freeze(self,p,now):return True
    def independently_durable_lane_commit(self,s):return self.origin.durable_lane_commit(s)
    def exact_native_preflight(self,m,p,now):return True
    def independently_durable_paid_source(self,body,raw,tag):return self.paid is True
    def exact_paid_resume(self,body,now):return body["observed"]==now
class Origin(unittest.TestCase):
 def test_actual_native_wire_lifecycle(self):
  with tempfile.TemporaryDirectory() as d:
   h=Host();keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))}
   shared=CorrectedOwnerFenceJournal(Path(d)/"fence.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,h)
   ledger=CorrectedOriginJournal(shared,b'Y'*32,b'X'*32,h,b'W'*32,b'R'*32);h.origin=ledger;h.paid=False;old=None
   for i,(phase,role,xp,level,points) in enumerate([("HOME",0,0,1,0),("CLASS",6,0,1,0),("MOUTH",6,1,2,1),("FIELD",6,2,2,1)],1):
    t=100+i;marker=dict(scope=ledger.scope,owner=UUID(uid(3)).hex,session=UUID(uid(4)).hex,phase=phase,realm=1,role=role,xp=xp,level=level,points=points,talents=[0]*4,revision=i,savedTick=t,previous="none" if old is None else hashraw(canonical(old)),proof=hex(i)[2:].zfill(64))
    plan=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(10+i),"ORIGIN",i,t,t+20,hashraw(canonical(marker)))
    raw=canonical([PREFLIGHT,marker]);tag=digest(b'Y'*32,raw,"sha256")
    self.assertIsNotNone(ledger.reserve(plan,raw,tag,t))
    observed=canonical([OBSERVED,marker]);otag=digest(b'Y'*32,observed,"sha256")
    with self.assertRaises(Refused):ledger.observe(plan,observed,otag)
    self.assertIsNotNone(ledger.start(plan,t));self.assertEqual(ledger.observe(plan,observed,otag),"observed")
    receipt=canonical([DURABLE,dict(marker=marker,nativeProfileSha=plan.intent,nativeFileSha=str(i)*64,actualWriteTick=t+1,originAttachment="origins:corrected_origin_profile")]);rtag=digest(b'X'*32,receipt,"sha256")
    with self.assertRaises(Refused):ledger.commit_native(plan,receipt,b'\0'*32)
    self.assertEqual(ledger.commit_native(plan,receipt,rtag),"committed")
    with self.assertRaises(Refused):ledger.recover(plan)
    self.assertIsNotNone(ledger.settle(plan,t+1));self.assertEqual(ledger.recover(plan),(receipt,rtag));old=marker
   marker=dict(old,session=UUID(uid(8)).hex,phase="PAID",xp=3,level=3,points=2,revision=5,savedTick=111,previous=hashraw(canonical(old)),proof="a"*64)
   plan=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(8),uid(15),"ORIGIN",5,111,131,hashraw(canonical(marker)))
   paid=dict(scope=ledger.scope,actor=marker["owner"],session=old["session"],nonce=UUID(uid(99)).hex,priorRevision=4,priorDigest=marker["previous"],receiptSha=marker["proof"],nativeFileSha="b"*64,inventoryBeforeSha="c"*64,inventoryAfterSha="d"*64,realm="articuno",role=6,xpBefore=2,xpAfter=3,levelBefore=2,levelAfter=3,routeBefore=3,routeAfter=4,pointsBefore=1,pointsAfter=2,talents=[0]*4,savedTick=110)
   praw=canonical([PAID,paid]);ptag=digest(b'W'*32,praw,"sha256");observed=canonical([OBSERVED,marker]);otag=digest(b'Y'*32,observed,"sha256")
   with self.assertRaises(Refused):ledger.reserve_paid(plan,observed,otag,praw,ptag,111)
   h.paid=True
   with self.assertRaises(Refused):ledger.reserve_paid(plan,observed,otag,praw,ptag,111)
   rr=canonical([RESUME,dict(scope=ledger.scope,actor=marker["owner"],sourceSession=old["session"],currentSession=marker["session"],sourceReceiptSha=marker["proof"],nativeFileSha=paid["nativeFileSha"],priorDigest=paid["priorDigest"],savedTick=110,observed=111)])
   with self.assertRaises(Refused):ledger.reserve_paid(plan,observed,otag,praw,ptag,111,rr,b'0'*32)
   self.assertIsNotNone(ledger.reserve_paid(plan,observed,otag,praw,ptag,111,rr,digest(b'R'*32,rr,"sha256")));self.assertIsNotNone(ledger.start(plan,111))
   receipt=canonical([DURABLE,dict(marker=marker,nativeProfileSha=plan.intent,nativeFileSha="e"*64,actualWriteTick=112,originAttachment="origins:corrected_origin_profile")]);rtag=digest(b'X'*32,receipt,"sha256")
   self.assertEqual(ledger.commit_native(plan,receipt,rtag),"committed");self.assertIsNotNone(ledger.settle(plan,112));old=marker
   shared.close();shared=CorrectedOwnerFenceJournal(Path(d)/"fence.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,h)
   ledger=CorrectedOriginJournal(shared,b'Y'*32,b'X'*32,h,b'W'*32,b'R'*32);h.origin=ledger;self.assertEqual(ledger.recover(plan),(receipt,rtag));self.assertEqual(ledger._head(uid(3)),old);shared.close()
if __name__=="__main__":unittest.main()
