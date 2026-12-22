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
    def no_native_dispatch(self,p):return True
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
 def test_actual_planned_class_before_reset(self):
  with tempfile.TemporaryDirectory() as d:
   h=Host();keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};shared=CorrectedOwnerFenceJournal(Path(d)/"fence.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,h);ledger=CorrectedOriginJournal(shared,b'Y'*32,b'X'*32,h);h.origin=ledger
   home=dict(scope=ledger.scope,owner=UUID(uid(3)).hex,session=UUID(uid(4)).hex,phase="HOME",realm=1,role=0,xp=0,level=1,points=0,talents=[0]*4,revision=1,savedTick=100,previous="none",proof="1"*64)
   missed=dict(home,savedTick=88,proof="9"*64)
   miss=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(99),"ORIGIN",1,80,91,hashraw(canonical(missed)))
   raw=canonical([PLANNED_ROUTE,dict(marker=missed,observed=80)]);ledger.reserve(miss,raw,digest(b'Y'*32,raw,"sha256"),81)
   self.assertIsNone(ledger.expire_planned(miss,90));self.assertIsNotNone(ledger.expire_planned(miss,92));self.assertIsNone(ledger._head(uid(3)))
   hp=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(11),"ORIGIN",1,92,120,hashraw(canonical(home)))
   raw=canonical([PLANNED_ROUTE,dict(marker=home,observed=92)]);ledger.reserve(hp,raw,digest(b'Y'*32,raw,"sha256"),93);ledger.start(hp,95);raw=canonical([OBSERVED,home]);ledger.observe(hp,raw,digest(b'Y'*32,raw,"sha256"));raw=canonical([DURABLE,dict(marker=home,nativeProfileSha=hp.intent,nativeFileSha="a"*64,actualWriteTick=100,originAttachment="origins:corrected_origin_profile")]);ledger.commit_native(hp,raw,digest(b'X'*32,raw,"sha256"));ledger.settle(hp,100)
   role=dict(home,phase="CLASS",role=3,revision=2,savedTick=112,previous=hashraw(canonical(home)),proof="2"*64)
   plan=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(12),"ORIGIN",2,104,124,hashraw(canonical(role)))
   raw=canonical([PLANNED_CLASS,dict(marker=role,observed=105)])
   with self.assertRaises(Refused):ledger.reserve(plan,raw,digest(b'Y'*32,raw,"sha256"),105)
   raw=canonical([PLANNED_CLASS,dict(marker=role,observed=104)]);ledger.reserve(plan,raw,digest(b'Y'*32,raw,"sha256"),105)
   observed=canonical([OBSERVED,role]);tag=digest(b'Y'*32,observed,"sha256")
   with self.assertRaises(Refused):ledger.observe(plan,observed,tag)
   ledger.start(plan,107);ledger.observe(plan,observed,tag)
   raw=canonical([DURABLE,dict(marker=role,nativeProfileSha=plan.intent,nativeFileSha="b"*64,actualWriteTick=113,originAttachment="origins:corrected_origin_profile")]);ledger.commit_native(plan,raw,digest(b'X'*32,raw,"sha256"));ledger.settle(plan,113);self.assertEqual(ledger._head(uid(3)),role)
   prev=role
   for revision,phase,observed_tick,due,xp in [(3,"MOUTH",116,124,1),(4,"FIELD",128,136,2)]:
    mark=dict(prev,phase=phase,xp=xp,level=2,points=1,revision=revision,savedTick=due,previous=hashraw(canonical(prev)),proof=str(revision)*64)
    p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(10+revision),"ORIGIN",revision,observed_tick,due+10,hashraw(canonical(mark)))
    raw=canonical([PLANNED_ROUTE,dict(marker=mark,observed=observed_tick)]);ledger.reserve(p,raw,digest(b'Y'*32,raw,"sha256"),observed_tick+1);ledger.start(p,observed_tick+2)
    raw=canonical([OBSERVED,mark]);ledger.observe(p,raw,digest(b'Y'*32,raw,"sha256"));raw=canonical([DURABLE,dict(marker=mark,nativeProfileSha=p.intent,nativeFileSha=str(revision)*64,actualWriteTick=due+1,originAttachment="origins:corrected_origin_profile")]);ledger.commit_native(p,raw,digest(b'X'*32,raw,"sha256"));ledger.settle(p,due+1);prev=mark
   self.assertEqual(ledger._head(uid(3)),prev);shared.close()
 def test_missed_started_actual_no_effect_without_character_progress(self):
  with tempfile.TemporaryDirectory() as d:
   h=Host();keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};shared=CorrectedOwnerFenceJournal(Path(d)/"fence.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,h);ledger=CorrectedOriginJournal(shared,b'Y'*32,b'X'*32,h,no_effect_key=b'N'*32);h.origin=ledger
   m=dict(scope=ledger.scope,owner=UUID(uid(3)).hex,session=UUID(uid(4)).hex,phase="HOME",realm=1,role=0,xp=0,level=1,points=0,talents=[0]*4,revision=1,savedTick=108,previous="none",proof="1"*64)
   p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(50),"ORIGIN",1,100,120,hashraw(canonical(m)))
   raw=canonical([PLANNED_ROUTE,dict(marker=m,observed=100)]);ledger.reserve(p,raw,digest(b'Y'*32,raw,"sha256"),101);ledger.start(p,102)
   no=dict(scope=ledger.scope,owner=m["owner"],session=m["session"],intended=p.intent,prior="none",due=108,observed=109,nativeFileSha="a"*64,outcome="NO_NATIVE_SCORE_DISPATCH")
   raw=canonical([NO_EFFECT,no]);tag=digest(b'N'*32,raw,"sha256")
   with self.assertRaises(Refused):ledger.commit_no_effect(p,raw,b'0'*32)
   self.assertEqual(ledger.commit_no_effect(p,raw,tag),"committed");self.assertEqual(ledger.commit_no_effect(p,raw,tag),"replay")
   a=canonical([OBSERVED,m])
   with self.assertRaises(Refused):ledger.observe(p,a,digest(b'Y'*32,a,"sha256"))
   self.assertIsNotNone(ledger.settle_no_effect(p,110));self.assertIsNone(ledger._head(uid(3)))
   with self.assertRaises(Refused):ledger.recover(p)
   m=dict(m,savedTick=120,proof="2"*64);p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(51),"ORIGIN",2,112,132,hashraw(canonical(m)))
   raw=canonical([PLANNED_ROUTE,dict(marker=m,observed=112)]);ledger.reserve(p,raw,digest(b'Y'*32,raw,"sha256"),113);ledger.start(p,114);raw=canonical([OBSERVED,m]);ledger.observe(p,raw,digest(b'Y'*32,raw,"sha256"));raw=canonical([DURABLE,dict(marker=m,nativeProfileSha=p.intent,nativeFileSha="b"*64,actualWriteTick=121,originAttachment="origins:corrected_origin_profile")]);ledger.commit_native(p,raw,digest(b'X'*32,raw,"sha256"));ledger.settle(p,121);self.assertEqual(ledger._head(uid(3)),m);shared.close()
if __name__=="__main__":unittest.main()
