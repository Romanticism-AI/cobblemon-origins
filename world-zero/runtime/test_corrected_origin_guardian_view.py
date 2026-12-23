"""Detached actual SQLite origin lineage and shared talent no-choice evidence.
Guardian receipt fixture HMACs are not a claim actual native Guardian played."""
import tempfile, unittest, os
from pathlib import Path
from uuid import UUID
from hmac import digest
from corrected_owner_fence import *
from corrected_origin_journal import *
from corrected_starter_service_journal import CorrectedStarterServiceJournal
from corrected_origin_worker import CorrectedOriginWorker,ACK
from test_corrected_origin_journal import Host,uid

def signed(domain,b,key):
 raw=canonical([domain,b]);return raw,digest(key,raw,"sha256")
class Guardian(unittest.TestCase):
 def test_role6_chain_and_shared_empty_talent(self):
  with tempfile.TemporaryDirectory() as d:
   h=Host();keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};s=CorrectedOwnerFenceJournal(Path(d)/"f.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,h)
   o=CorrectedOriginJournal(s,b'Y'*32,b'X'*32,h,b'W'*32,b'R'*32,b'N'*32);h.origin=o;h.paid=False
   service=CorrectedStarterServiceJournal(s,o,object(),b'P'*32,b'Q'*32,b'W'*32,h);w=CorrectedOriginWorker(o,service,b'A'*32,UUID(int=9))
   old=None;class_receipt=None
   for i,(phase,role,xp,level,points) in enumerate([("HOME",0,0,1,0),("CLASS",6,0,1,0),("MOUTH",6,1,2,1)],1):
    t=2**33+i*20;m=dict(scope=o.scope,owner=UUID(int=3).hex,session=UUID(int=4).hex,phase=phase,realm=2,role=role,xp=xp,level=level,points=points,talents=[0]*4,revision=i,savedTick=t,previous="none" if old is None else hashraw(canonical(old)),proof=str(i)*64)
    p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(20+i),"ORIGIN",i,t,t+20,hashraw(canonical(m)))
    o.reserve(p,*signed(PREFLIGHT,m,b'Y'*32),t);o.start(p,t);o.observe(p,*signed(OBSERVED,m,b'Y'*32))
    rr=signed(DURABLE,dict(marker=m,nativeProfileSha=p.intent,nativeFileSha=str(i)*64,actualWriteTick=t,originAttachment="origins:corrected_origin_profile"),b'X'*32);o.commit_native(p,*rr);o.settle(p,t)
    if phase=="CLASS":class_receipt=rr
    old=m
   a=dict(scope=o.scope,boot=UUID(int=9).hex,owner=old["owner"],session=old["session"],phase="ADMISSION",intent="0"*64,nonce="none",tick=t,fresh=False);w.ingest_ack(*signed(ACK,a,b'A'*32));row=w.admission_rows(t)[0]
   import base64
   self.assertEqual(base64.b64decode(row["guardianClass"]["raw"]),class_receipt[0]);self.assertEqual(bytes.fromhex(row["guardianClass"]["tag"]),class_receipt[1]);self.assertTrue(row["emptyTalent"])
   out=os.environ.get("ORIGIN_GUARDIAN_CONTROL_FIXTURE")
   if out:
    raw,tag=w.control(1,t,b'F'*32);Path(out).write_bytes(tag+raw)
   tp=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(99),"TALENT",4,t+1,t+10,"a"*64)
   s.reserve(tp,digest(keys["TALENT"],DOMAIN+b"PLAN\0"+canonical(tp.body()),"sha256"),t+1)
   self.assertFalse(w.admission_rows(t+1)[0]["emptyTalent"]);s.close()
 def test_exact_planned_guardian_due_no_effect_and_retry(self):
  with tempfile.TemporaryDirectory() as d:
   h=Host();keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};s=CorrectedOwnerFenceJournal(Path(d)/"f.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,h)
   o=CorrectedOriginJournal(s,b'Y'*32,b'X'*32,h,b'W'*32,b'R'*32,b'N'*32);svc=CorrectedStarterServiceJournal(s,o,object(),b'P'*32,b'Q'*32,b'W'*32,h);w=CorrectedOriginWorker(o,svc,b'A'*32,UUID(int=9));s.host=o.host=svc.host=w
   t=2**33;home=dict(scope=o.scope,owner=UUID(int=3).hex,session=UUID(int=4).hex,phase="HOME",realm=2,role=0,xp=0,level=1,points=0,talents=[0]*4,revision=1,savedTick=t+8,previous="none",proof="a"*64)
   def ack(m,phase,t,p=None,fresh=False):
    w.ingest_ack(*signed(ACK,dict(scope=o.scope,boot=UUID(int=9).hex,owner=m["owner"],session=m["session"],phase=phase,intent="0"*64 if phase=="ADMISSION" else hashraw(canonical(m)),nonce="none" if p is None else UUID(p.nonce).hex,tick=t,fresh=fresh),b'A'*32))
   def reserve(m,t,domain):
    ack(m,"ADMISSION",t,fresh=m["phase"]=="HOME");ack(m,"PREFLIGHT",t,fresh=m["phase"]=="HOME");return w.reserve(*signed(domain,dict(marker=m,observed=t),b'Y'*32),t)[0]
   def finish(m,p,t):
    ack(m,"RESERVED",t+2,p);w.start(p,t+2);w.observe(p,*signed(OBSERVED,m,b'Y'*32));ack(m,"READBACK",t+9,p);w.commit_origin(p,*signed(DURABLE,dict(marker=m,nativeProfileSha=p.intent,nativeFileSha="b"*64,actualWriteTick=t+8,originAttachment="origins:corrected_origin_profile"),b'X'*32),t+9)
   hp=reserve(home,t,PLANNED_ROUTE);finish(home,hp,t)
   t+=20;guardian=dict(home,phase="CLASS",role=6,revision=2,savedTick=t+8,previous=hashraw(canonical(home)),proof="c"*64)
   with self.assertRaises(Refused):reserve(guardian,t,PLANNED_CLASS)
   p=reserve(guardian,t,PLANNED_GUARDIAN)
   with self.assertRaises(Refused):w.start(p,t+1)
   ack(guardian,"RESERVED",t+2,p);w.start(p,t+2)
   unchanged=signed(NO_EFFECT,dict(scope=o.scope,owner=guardian["owner"],session=guardian["session"],intended=p.intent,prior=guardian["previous"],due=t+8,observed=t+9,nativeFileSha="d"*64,outcome="NO_NATIVE_SCORE_DISPATCH"),b'N'*32)
   with self.assertRaises(Refused):w.commit_origin(p,*unchanged,t+9)
   ack(guardian,"READBACK",t+9,p);w.commit_origin(p,*unchanged,t+9);self.assertEqual(o._head(uid(3)),home)
   t+=20;guardian.update(savedTick=t+8,proof="e"*64);retry=reserve(guardian,t,PLANNED_GUARDIAN);self.assertEqual(retry.revision,3);finish(guardian,retry,t);self.assertEqual(o._head(uid(3)),guardian);s.close()
if __name__=="__main__":unittest.main()
