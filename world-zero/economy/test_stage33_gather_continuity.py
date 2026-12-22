"""Real SQLite shared wear continuity with synthetic native inventory receipts."""
from dataclasses import replace,asdict
from tempfile import TemporaryDirectory
from uuid import UUID
from pathlib import Path
from hmac import digest
import unittest
from stage33_gather_continuity import *
from stage33_owner_fence import LANES,DOMAIN as FENCE
U=lambda i:str(UUID(int=i))
class FH:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 def __init__(self,xp):self.xp=xp;self.wear=();self.freeze=True
 def progress(self,*a):return self.xp
 def current_wear(self,*a):return self.wear
 def fresh_enrollment_authorized(self,*a):return True
 def paid_final_hit(self,*a):return self.paid
 def exact_native_gather_source(self,*a):return True
 def exact_native_service_custody(self,*a):return True
 def exact_wear_started(self,*a):return self.freeze
 def native_wear_saved_tick(self,*a):return self.tick
 def native_wear_wire(self,*a):return self.wire
 def native_wear_same_file_frozen(self,*a):return self.freeze
class Test(unittest.TestCase):
 def test_issue_harvest_first_service_harvest_repair_continue(self):
  owner,world,session,deploy=map(U,(1,2,3,4));serial=U(5);issuer='a'*64;tool='owrh_uses2';td=tool_digest(tool);source='9d5a497ead711822fd97db3e476e9f688262e89792f639d1ab10f3eed9875d92'
  book=object.__new__(Book);book.source={'stormfern_fiber':(1,5,500,source)} # explicitly synthetic source fixture; no current provider archive available
  host=Host(Progress(owner,world,GEOMETRY,0,None,(0,0,0)));keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};gk=b'g'*32;sk=b's'*32;co=b'c'*32;fh=FH()
  with TemporaryDirectory() as d:
   fp=Path(d)/'f';sp=Path(d)/'s';f=OwnerFenceJournal(fp,world,deploy,keys,co,fh);j=Journal(sp,book,f,gk,sk,create=True);fh.ledger=j
   revision=0
   try:
    j.enroll(host,owner)
    def transact(t,negative=False):
     nonlocal revision,j
     revision+=1;tick=t.tick();scope=SharedPlan(world,deploy,owner,session,t.nonce(),t.lane(),revision,tick,tick+70,h(canon(asdict(t))))
     if t.gather:host.paid=t.gather.paid
     j.prepare(host,scope,service=t.service)
     tag=digest(keys[scope.lane],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256')
     f.reserve(scope,tag,tick);f.start(scope,tag,tick);j.start(host,scope)
     host.tick=tick+1;host.xp=t.after.xp;host.wear=t.after.wear;d=body(t,scope,host.tick);d['nativeFileSha']=h(canon(asdict(t))+b'fixture-only')
     raw=canon(d);key=gk if t.gather else sk;host.wire=Wire(raw,digest(key,DOMAIN+raw,'sha256'))
     if negative:
      good=host.wire;host.wire=replace(good,tag=b'x'*32)
      with self.assertRaises(ValueError):j.recover(host,scope)
      host.wire=good;host.freeze=False
      with self.assertRaises(ValueError):j.recover(host,scope)
      host.freeze=True
     settled=j.recover(host,scope);self.assertIsNotNone(f.outstanding(owner));j.close();j=Journal(sp,book,f,gk,sk);fh.ledger=j
     self.assertEqual(j.durable(scope),settled);self.assertEqual(j.recover(host,scope),settled)
     st=digest(keys[scope.lane],FENCE+b'SETTLE\0'+canonical(settled.body()),'sha256');self.assertEqual(f.settle(settled,st),'settled')
    def service(kind,n,tick,part=None,grade=0,src=ISSUER):
     return Service(U(n),owner,world,session,'zapdos',tick,kind,tool,0,0 if kind=='ISSUE_STARTER' else 40,serial,issuer,part,grade,False,'b'*64,'c'*64,src)
    q=service('ISSUE_STARTER',20,100);transact(service_plan(j.current(owner),q),True)
    with self.assertRaises(ValueError):service_plan(j.current(owner),replace(q,nonce=U(21),serial=U(6)))
    def harvest(n,tick):
     before=j.current(owner);v=before.wear[0];p=PaidGather(U(n),owner,world,session,GEOMETRY,'stormfern_fiber',1,tick,0,tick+500,v.uses,v.uses-3,0,1,serial,td,'d'*64,'e'*64,source,True,True,True,before.wear,(replace(v,uses=v.uses-3),))
     transact(gather_plan(book,before,p))
    for i in range(4):harvest(30+i,200+i*60)
    self.assertEqual(j.current(owner).wear[0].uses,0)
    q=service('FIRST_SERVICE',40,500,'stormfern_wrap',1,STARTER);transact(service_plan(j.current(owner),q))
    harvest(41,560);harvest(42,620)
    q=service('PAID_REPAIR',43,680,'stormfern_wrap',1,WORKSHOP)
    with self.assertRaises(ValueError):service_plan(j.current(owner),replace(q,serial=U(99)))
    transact(service_plan(j.current(owner),q));harvest(44,740)
    xp,levels,wear=j.levels(owner);self.assertEqual(xp,(0,35,0));self.assertEqual(levels,(1,2,1));self.assertEqual(wear[0].uses,7);self.assertEqual(j.current(owner).xp.revision,7)
   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
