import tempfile,unittest
from pathlib import Path
from uuid import UUID
from hmac import digest
from corrected_owner_fence import *
from corrected_origin_journal import *
from corrected_starter_service_journal import CorrectedStarterServiceJournal,verify_native_custody,marker,PREFLIGHT as SPREFLIGHT,CUSTODY,PLANNED

def uid(n):return str(UUID(int=n))
class Host:
 def current_authenticated(self,p,now):return True
 def exclusive_native_freeze(self,p,now):return True
 def exact_native_preflight(self,m,p,now):return True
 def exact_native_starter_preflight(self,p,m,now):return True
 def independently_durable_paid_source(self,body,raw,tag):return self.service.independently_durable_paid_source(body,raw,tag)
 def independently_durable_lane_commit(self,s):return (self.origin if s.plan.lane=="ORIGIN" else self.service).durable_lane_commit(s)
class Acquisition:
 def __init__(self):self.commit=None
 def service_custody(self,owner,part):
  return dict(owner=owner,realm=2,toolSerial=uid(6),toolUnitSHA="a"*64,toolIssueSHA="b"*64,wearBefore=2,partIssueSHA="d"*64)
 def settle_starter_service(self,p,*args):
  e=verify_native_custody(p,*args)
  if self.commit is not None:assert self.commit==(p,e.receiptSha)
  self.commit=(p,e.receiptSha)
 def durable_starter_service(self,p,receipt):return self.commit==(p,receipt)
class Starter(unittest.TestCase):
 def test_full_corrected_field_use_and_origin_join(self):
  with tempfile.TemporaryDirectory() as d:
   host=Host();keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};shared=CorrectedOwnerFenceJournal(Path(d)/"fence.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,host)
   origin=CorrectedOriginJournal(shared,b'Y'*32,b'X'*32,host,b'W'*32);host.origin=origin;old=None
   for i,(phase,role,xp,level,points) in enumerate([("HOME",0,0,1,0),("CLASS",6,0,1,0),("MOUTH",6,1,2,1),("FIELD",6,2,2,1)],1):
    now=100+i;m=dict(scope=origin.scope,owner=UUID(uid(3)).hex,session=UUID(uid(4)).hex,phase=phase,realm=2,role=role,xp=xp,level=level,points=points,talents=[0]*4,revision=i,savedTick=now,previous="none" if old is None else hashraw(canonical(old)),proof=str(i)*64)
    p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(10+i),"ORIGIN",i,now,now+20,hashraw(canonical(m)))
    raw=canonical([PREFLIGHT,m]);origin.reserve(p,raw,digest(b'Y'*32,raw,"sha256"),now);origin.start(p,now)
    raw=canonical([OBSERVED,m]);origin.observe(p,raw,digest(b'Y'*32,raw,"sha256"))
    raw=canonical([DURABLE,dict(marker=m,nativeProfileSha=p.intent,nativeFileSha=str(i)*64,actualWriteTick=now,originAttachment="origins:corrected_origin_profile")]);origin.commit_native(p,raw,digest(b'X'*32,raw,"sha256"));origin.settle(p,now);old=m
   acquisition=Acquisition();service=CorrectedStarterServiceJournal(shared,origin,acquisition,b'V'*32,b'U'*32,b'W'*32,host);host.service=service
   m=dict(scope=origin.scope,owner=old["owner"],session=old["session"],nonce=UUID(uid(20)).hex,prior=hashraw(canonical(old)),realm=2,role=6,grade=1,selected=0,toolSerial=UUID(uid(6)).hex,toolSha="a"*64,toolIssueSha="b"*64,wearBefore=2,wearAfter=10,partSha="c"*64,partIssueSha="d"*64,beforeInv="e"*64,afterInv="f"*64,pointsBefore=1,talents=[0]*4,tick=110)
   p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(20),"FIELD_USE",5,106,130,hashraw(canonical(m)))
   raw=canonical([PLANNED,dict(marker=m,observed=106)]);service.reserve(p,raw,digest(b'V'*32,raw,"sha256"),107)
   summary=canonical([PAID,dict(scope=m["scope"],actor=m["owner"],session=m["session"],nonce=m["nonce"],priorRevision=4,priorDigest=m["prior"],receiptSha=p.intent,nativeFileSha="1"*64,inventoryBeforeSha=m["beforeInv"],inventoryAfterSha=m["afterInv"],realm="zapdos",role=6,xpBefore=2,xpAfter=3,levelBefore=2,levelAfter=3,routeBefore=3,routeAfter=4,pointsBefore=1,pointsAfter=2,talents=m["talents"],savedTick=110)])
   source=canonical([CUSTODY,dict(marker=m,markerSha=p.intent,nativeFileSha="1"*64,summarySha=hashraw(summary))]);st=digest(b'U'*32,source,"sha256");pt=digest(b'W'*32,summary,"sha256")
   with self.assertRaises(Refused):service.commit_native(p,source,st,summary,pt)
   service.start(p,108)
   with self.assertRaises(Refused):service.commit_native(p,source,b'0'*32,summary,pt)
   source_value=json.loads(source);source_value[1]["marker"]["wearAfter"]=11;wrong=canonical(source_value)
   with self.assertRaises(Refused):service.commit_native(p,wrong,digest(b'U'*32,wrong,"sha256"),summary,pt)
   e=service.commit_native(p,source,st,summary,pt);self.assertEqual(e.receiptSha,p.intent);self.assertFalse(service.independently_durable_paid_source(json.loads(summary)[1],summary,pt));service.settle(p,111);self.assertTrue(service.independently_durable_paid_source(json.loads(summary)[1],summary,pt))
   paid=dict(old,phase="PAID",xp=3,level=3,points=2,revision=5,savedTick=110,previous=m["prior"],proof=p.intent)
   op=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,uid(1),uid(2),uid(3),uid(4),uid(21),"ORIGIN",6,112,132,hashraw(canonical(paid)))
   observed=canonical([OBSERVED,paid]);origin.reserve_paid(op,observed,digest(b'Y'*32,observed,"sha256"),summary,pt,112);origin.start(op,112)
   rr=canonical([DURABLE,dict(marker=paid,nativeProfileSha=op.intent,nativeFileSha="2"*64,actualWriteTick=112,originAttachment="origins:corrected_origin_profile")]);origin.commit_native(op,rr,digest(b'X'*32,rr,"sha256"));origin.settle(op,112)
   self.assertEqual(origin._head(uid(3)),paid);shared.close()
if __name__=="__main__":unittest.main()
