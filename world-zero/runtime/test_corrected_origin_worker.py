"""Detached SQLite transport conformance; fixture HMACs only, no real actor."""
import tempfile, unittest
from pathlib import Path
from uuid import UUID
from hmac import digest
from corrected_owner_fence import *
from corrected_origin_journal import *
from corrected_starter_service_journal import CorrectedStarterServiceJournal,PLANNED as STARTER_PLANNED,CUSTODY
from corrected_origin_worker import CorrectedOriginWorker,ACK
from test_corrected_starter_service_journal import Acquisition

def uid(n):return str(UUID(int=n))
def signed(domain,body,key):
    raw=canonical([domain,body]);return raw,digest(key,raw,"sha256")
class Worker(unittest.TestCase):
 def test_planned_native_ack_and_durable_release(self):
  with tempfile.TemporaryDirectory() as d:
   keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))}
   s=CorrectedOwnerFenceJournal(Path(d)/"f.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,object())
   o=CorrectedOriginJournal(s,b'Y'*32,b'X'*32,object(),b'W'*32,b'R'*32,b'N'*32)
   service=CorrectedStarterServiceJournal(s,o,Acquisition(),b'P'*32,b'Q'*32,b'W'*32,object())
   worker=CorrectedOriginWorker(o,service,b'A'*32,UUID(int=9));s.host=o.host=service.host=worker
   old=None
   for i,(phase,role,xp,level,points) in enumerate([("HOME",0,0,1,0),("CLASS",2,0,1,0),("MOUTH",2,1,2,1),("FIELD",2,2,2,1)],1):
    t=2**33+i*20;m=dict(scope=o.scope,owner=UUID(uid(3)).hex,session=UUID(uid(4)).hex,phase=phase,realm=2,role=role,xp=xp,level=level,points=points,talents=[0]*4,revision=i,savedTick=t+8,previous="none" if old is None else hashraw(canonical(old)),proof=hex(i)[2:].zfill(64))
    pre=signed(PLANNED_CLASS if phase=="CLASS" else PLANNED_ROUTE,dict(marker=m,observed=t),b'Y'*32)
    def ack(phase,now,p=None,fresh=False,boot=UUID(int=9).hex,session=m["session"]):
      return signed(ACK,dict(scope=o.scope,boot=boot,owner=m["owner"],session=session,phase=phase,intent="0"*64 if phase=="ADMISSION" else hashraw(canonical(m)),nonce="none" if p is None else UUID(p.nonce).hex,tick=now,fresh=fresh),b'A'*32)
    with self.assertRaises(Refused):worker.reserve(*pre,t)
    with self.assertRaises(Refused):worker.ingest_ack(*ack("PREFLIGHT",t,boot=UUID(int=10).hex))
    worker.ingest_ack(*ack("ADMISSION",t,fresh=phase=="HOME"))
    worker.ingest_ack(*ack("PREFLIGHT",t,fresh=phase=="HOME"))
    p,res=worker.reserve(*pre,t);self.assertEqual(p.revision,i)
    with self.assertRaises(Refused):worker.start(p,t+1)
    worker.ingest_ack(*ack("RESERVED",t+1,p,session=UUID(int=5).hex))
    with self.assertRaises(Refused):worker.start(p,t+1)
    worker.ingest_ack(*ack("RESERVED",t+2,p))
    worker.start(p,t+2)
    worker.observe(p,*signed(OBSERVED,m,b'Y'*32))
    receipt=signed(DURABLE,dict(marker=m,nativeProfileSha=p.intent,nativeFileSha="c"*64,actualWriteTick=t+8,originAttachment="origins:corrected_origin_profile"),b'X'*32)
    with self.assertRaises(Refused):worker.commit_origin(p,*receipt,t+9)
    worker.ingest_ack(*ack("READBACK",t+9,p))
    self.assertIsNotNone(worker.commit_origin(p,*receipt,t+9));self.assertEqual(o._head(p.owner),m)
    old=m
   # Detached fixture acquisition witnesses exactly one service and native
   # independently signed custody+summary; test resumed distinct actor session.
   t+=20
   sm=dict(scope=o.scope,owner=old["owner"],session=old["session"],nonce=UUID(int=30).hex,prior=hashraw(canonical(old)),realm=2,role=2,grade=1,selected=0,toolSerial=UUID(int=6).hex,toolSha="a"*64,toolIssueSha="b"*64,wearBefore=2,wearAfter=10,partSha="c"*64,partIssueSha="d"*64,beforeInv="e"*64,afterInv="f"*64,pointsBefore=1,talents=[0]*4,tick=t+8)
   def emit(m,phase,t,plan=None):
    a=dict(scope=o.scope,boot=UUID(int=9).hex,owner=m["owner"],session=m["session"],phase=phase,intent=hashraw(canonical(m)),nonce="none" if plan is None else UUID(plan.nonce).hex,tick=t,fresh=False)
    worker.ingest_ack(*signed(ACK,a,b'A'*32))
   # An unstarted expired service cannot consume the tool/part, and
   # the archived exact intent must not block a new actual paid attempt.
   stale=dict(sm,nonce=UUID(int=29).hex);emit(stale,"PREFLIGHT",t);oldp,_=worker.reserve(*signed(STARTER_PLANNED,dict(marker=stale,observed=t),b'P'*32),t)
   with self.assertRaises(Refused):service.expire_unstarted(oldp,oldp.expires+1)
   emit(stale,"UNSTARTED",oldp.expires+1,oldp);service.expire_unstarted(oldp,oldp.expires+1)
   self.assertEqual(s._row(oldp)[1],"expired");self.assertIsNotNone(s.db.execute("SELECT 1 FROM corrected_starter_expired_v1 WHERE nonce=?",(oldp.nonce,)).fetchone());self.assertIsNone(service.acquisition.commit)
   t=oldp.expires+2;sm["tick"]=t+8
   emit(sm,"PREFLIGHT",t);sp,_=worker.reserve(*signed(STARTER_PLANNED,dict(marker=sm,observed=t),b'P'*32),t)
   emit(sm,"RESERVED",t+2,sp);worker.start(sp,t+2)
   summary=dict(scope=o.scope,actor=sm["owner"],session=sm["session"],nonce=sm["nonce"],priorRevision=4,priorDigest=sm["prior"],receiptSha=sp.intent,nativeFileSha="1"*64,inventoryBeforeSha=sm["beforeInv"],inventoryAfterSha=sm["afterInv"],realm="zapdos",role=2,xpBefore=2,xpAfter=3,levelBefore=2,levelAfter=3,routeBefore=3,routeAfter=4,pointsBefore=1,pointsAfter=2,talents=[0]*4,savedTick=t+8)
   sr,st=signed(PAID,summary,b'W'*32);cr,ct=signed(CUSTODY,dict(marker=sm,markerSha=sp.intent,nativeFileSha="1"*64,summarySha=hashraw(sr)),b'Q'*32)
   emit(sm,"READBACK",t+9,sp);worker.commit_starter(sp,cr,ct,sr,st,t+9)
   t+=20;paid=dict(old,session=UUID(int=31).hex,phase="PAID",xp=3,level=3,points=2,revision=5,savedTick=t,previous=sm["prior"],proof=sp.intent)
   resume=dict(scope=o.scope,actor=paid["owner"],sourceSession=sm["session"],currentSession=paid["session"],sourceReceiptSha=sp.intent,nativeFileSha="1"*64,priorDigest=sm["prior"],savedTick=sm["tick"],observed=t)
   emit(paid,"PREFLIGHT",t);observed=signed(OBSERVED,paid,b'Y'*32)
   with self.assertRaises(Refused):worker.reserve(*observed,t)
   worker.ingest_resume(*signed(RESUME,resume,b'R'*32));op,_=worker.reserve(*observed,t)
   self.assertEqual(op.revision,6);emit(paid,"RESERVED",t+2,op);worker.start(op,t+2)
   emit(paid,"READBACK",t+9,op);worker.commit_origin(op,*signed(DURABLE,dict(marker=paid,nativeProfileSha=op.intent,nativeFileSha="2"*64,actualWriteTick=t+8,originAttachment="origins:corrected_origin_profile"),b'X'*32),t+9)
   self.assertEqual(o._head(uid(3)),paid);self.assertEqual(service.acquisition.commit,(sp,sp.intent))
   s.close()
if __name__=="__main__":unittest.main()
