"""Fresh normal+paired stock head continuation through real SQLite, synthetic native proof."""
from test_capture_stock_barter import (BarterTest, Host, FenceHost, id, BarterRequest,
 OwnerFenceJournal, FENCE_DOMAIN, fence_canonical, pair_plans, projection)
from capture_ball_economy_review import APR,BALL,Request,canon,h
from capture_stock_barter import FencePlan
from capture_stock_v2_wire import fields,before_head,DOMAIN
from capture_stock_v2_journal import CaptureSupplyV2
from capture_stock_proof_bridge import NativeWire,NativeScope
from capture_supply_journal import nonce
from capture_ball_throw_journal import ThrowRequest,ThrowStarted
from dataclasses import asdict,replace
from hmac import digest
import json
from capture_stock_barter import DOMAIN as BARTER_DOMAIN
from capture_stock_throw_correlation import Seat,Binding,fields as throw_fields,DOMAIN as THROW_DOMAIN,CaptureStageScope,candidate_policy,ROSTER
from uuid import UUID
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

class V2Host(Host):
 def exact_projected_paid_throw(self,p,scope,binding):return self.projected==binding
 def native_paid_throw_seat(self,p,native):return self.seat
 def native_throw_correlation_wire(self,p,native):return self.correlation
 def native_throw_correlation_frozen(self,*args):return self.freeze
 def native_v2_prior_credit_head(self,p):return self.head
 def native_receipt_frozen(self,*a):return self.freeze
 def proof_v2(self,p,action,scope,tick,slot):
  self.scope=NativeScope(p.before.owner,p.before.world,p.after.last_nonce,scope.session,tick,slot)
  self.head=before_head(self.reg,p.before)
  body=fields(self.reg,action,canon(asdict(p)),p.before,p.after,scope_plan=scope,tick=tick,selected=slot)
  body['nativeFileSha']=h(canon(asdict(p))+b' v2 synthetic native file')
  raw=canon(body);self.wire=NativeWire(raw,digest(self.key,DOMAIN+raw,'sha256'))
class V2FenceHost(FenceHost):
 def independently_durable_lane_commit(self,s):
  if s.plan.lane=='CAPTURE_STOCK':return s==self.ledger.durable_stock_v2(s.plan)
  return super().independently_durable_lane_commit(s)
class V2Test(unittest.TestCase):
 ledger_cls=CaptureSupplyV2;host_cls=V2Host;extra_keys=()
 def extra_args(self,temp):return self.extra_keys
 def before_start_throw(self,j,host,p,scope):pass
 def after_first_throw(self,f,j,host,scope,rev,tag,settle_tag):pass
 def after_final(self,j,host,nodes,start,finish):pass
 def test_complete_earned_stock_pair_continuation_and_throw(self):
  setup=BarterTest();setup.setUp();reg=setup.reg;keys=setup.keys;coordinator=setup.coordinator
  stock=b'v'*32;throw_key=b't'*32;host=self.host_cls(reg,stock);fh=V2FenceHost();rev={id(1):0,id(2):0}
  with TemporaryDirectory() as temp:
   fp=Path(temp)/'fence';sp=Path(temp)/'stock'
   def reopen(create=False):
    f=OwnerFenceJournal(fp,reg.world,id(100),keys,coordinator,fh)
    j=self.ledger_cls(sp,setup.review,reg,f,setup.native_key,stock,throw_key,*self.extra_args(temp),create=create);fh.ledger=j
    return f,j
   f,j=reopen(True)
   def tag(p):return digest(keys[p.lane],FENCE_DOMAIN+b'PLAN\0'+fence_canonical(p.body()),'sha256')
   def settle_tag(s):return digest(keys[s.plan.lane],FENCE_DOMAIN+b'SETTLE\0'+fence_canonical(s.body()),'sha256')
   def start(p,session,tick,dispatch=True):
    owner=p.before.owner;rev[owner]+=1;scope=FencePlan(reg.world,f.deployment,owner,session,p.after.last_nonce,'CAPTURE_STOCK',rev[owner],tick,tick+80,h(canon(asdict(p))))
    f.reserve(scope,tag(scope),tick)
    if dispatch:f.start(scope,tag(scope),tick)
    return scope
   def finish(p,action,scope,tick,slot=0,throw=False,negative=False,restart=False):
    nonlocal f,j
    host.proof_v2(p,action,scope,tick,slot);host.state[p.before.owner]=p.after
    if throw:
     host.seat=host.projected.seat
     native_file=json.loads(host.wire.raw)['nativeFileSha']
     raw=canon(throw_fields(p,host.throw,scope,host.seat,native_file,h(host.wire.raw)));host.correlation=NativeWire(raw,digest(throw_key,THROW_DOMAIN+raw,'sha256'))
     wrong=json.loads(raw);wrong['projectile']=id(404);bad=canon(wrong);good=host.correlation
     host.correlation=NativeWire(bad,digest(throw_key,THROW_DOMAIN+bad,'sha256'))
     with self.assertRaises(ValueError):j.recover_v2(host,scope.nonce,scope,throw=True)
     self.assertEqual(j.owner(scope.owner)[3],p.before.credits);self.assertIsNotNone(f.outstanding(scope.owner))
     host.correlation=good
    if negative:
     good=host.wire;host.wire=replace(good,tag=b'x'*32)
     with self.assertRaises(ValueError):j.recover_v2(host,scope.nonce,scope,throw=throw)
     host.wire=good;head=host.head;host.head='0'*64
     with self.assertRaises(ValueError):j.recover_v2(host,scope.nonce,scope,throw=throw)
     host.head=head;host.freeze=False
     with self.assertRaises(ValueError):j.recover_v2(host,scope.nonce,scope,throw=throw)
     host.freeze=True
     self.assertEqual(j.owner(scope.owner)[3],p.before.credits)
    s=j.recover_v2(host,scope.nonce,scope,throw=throw);self.assertIsNotNone(f.outstanding(scope.owner))
    if throw:
     with self.assertRaises(ValueError):j.durable_paid_throw(scope)
    if restart:
     j.close();f.close();f,j=reopen()
     self.assertEqual(j.durable_stock_v2(scope),s)
     self.assertEqual(j.recover_v2(host,scope.nonce,scope,throw=throw),s)
     with self.assertRaises(ValueError):j.durable_stock_v2(replace(scope,session=id(999)))
    self.assertEqual(f.settle(s,settle_tag(s)),'settled');self.assertIsNone(f.outstanding(scope.owner))
    self.assertEqual(j.owner(scope.owner)[3],p.after.credits)
    if throw:
     evidence=j.durable_paid_throw(scope);self.assertEqual(evidence.receipt,s.receipt)
     seat=host.projected.seat;actual=host.throw
     token=dict(scope=CaptureStageScope(UUID(scope.deployment),UUID(scope.world)).fields(),slot=seat.slot,generation=seat.generation,actor=UUID(scope.owner).hex,session=UUID(scope.session).hex,entity=UUID(actual.nativeOriginal).hex,pokemon=UUID(actual.pokemon).hex,ballReservation=UUID(scope.nonce).hex,paidBallProofSha=seat.paidBallProofSha,unitFingerprint=seat.modeUnitFingerprint,ballItem=BALL,witness=seat.modeWitness,projectile=UUID(actual.projectile).hex,paidDebitProofSha=actual.independentNativeProof,throwTick=actual.actualTick,hitTick=actual.actualTick+4,eventTick=actual.actualTick+20,outcome='CAPTURED')
     self.assertTrue(evidence.matches_native_token(token))
     self.assertFalse(evidence.matches_native_token(dict(token,projectile=UUID(id(999)).hex)))
     self.assertFalse(evidence.matches_native_token(dict(token,throwTick=actual.actualTick+1)))
     self.assertFalse(evidence.matches_native_token(dict(token,eventTick=actual.actualTick-1)))
   try:
    for owner in rev:j.enroll(host,owner)
    nodes=[n for n,r in setup.review.nodes.items() if r['realm']=='Articuno']
    for epoch in (100,1500):
     for i,node in enumerate(nodes):
      owner=id(1) if i<4 else id(2);t=epoch+i*40
      self.assertIsNone(j.harvest(host,owner,host.take(owner,node,t,40+i)))
      self.assertIsNone(j.harvest(host,owner,host.take(owner,node,t+8,40+i)))
      p=j.harvest(host,owner,host.take(owner,node,t+16,40+i));scope=start(p,p.hit.session,p.hit.tick);j.start(host,nonce(p))
      if epoch==100 and i==0:
       with self.assertRaises(PermissionError):j.recover(host,nonce(p))
      finish(p,'harvest_apricorn' if p.item==APR else 'harvest_raw_copper',scope,p.hit.tick,negative=(epoch==100 and i==0),restart=(epoch==100 and i==0))
    def craft(owner,action,tick,ni,restart=False):
     req=Request(id(ni),owner,reg.world,'Articuno',action,tick,True,True,True,True);p=j.prepare_craft(host,req);ready=tick+p.work_ticks
     scope=start(p,id(20),ready);j.start(host,req.nonce);finish(p,action,scope,ready,restart=restart)
    craft(id(2),'blacksmith_refine',1800,80);craft(id(2),'blacksmith_refine',1860,81)
    req=BarterRequest(id(200),reg.world,'Articuno',id(1),id(201),id(202),id(2),id(203),id(204),2000,2070)
    p=projection(reg,req,host.state[id(1)],host.state[id(2)])
    a,b=pair_plans(reg,p,f.deployment,rev[id(1)]+1,rev[id(2)]+1);rev[id(1)]+=1;rev[id(2)]+=1;fh.plan=p;fh.pair=(a,b)
    j.reserve_barter(host,p,a,tag(a),b,tag(b),2000);j.start_barter(host,p,a,tag(a),b,tag(b),2010)
    aw,bw=setup.proof(p,'apricorn',a,2011),setup.proof(p,'metal',b,2011)
    # A newly authenticated side cannot alias a prior native stock file.
    aliased=json.loads(aw.raw);aliased['nativeFileSha']=j.db.execute('SELECT native_file FROM capture_native_custody LIMIT 1').fetchone()[0]
    raw=canon(aliased);wrong=replace(aw,raw=raw,tag=digest(setup.native_key,BARTER_DOMAIN+raw,'sha256'))
    with self.assertRaises(ValueError):j.recover_barter(host,p,a,b,wrong,bw)
    self.assertEqual(j.owner(id(1))[3],(8,0,0,0));self.assertIsNotNone(f.outstanding(id(2)))
    host.state[id(1)]=p.apricorn.after;host.state[id(2)]=p.metal.after
    sa,sb=j.recover_barter(host,p,a,b,aw,bw);self.assertEqual(f.settle_pair(sa,settle_tag(sa),sb,settle_tag(sb)),'settled')
    craft(id(1),'artisan_assemble',2100,82,restart=True);craft(id(2),'artisan_assemble',2160,83)
    self.assertEqual(j.owner(id(1))[3],(0,0,0,4));self.assertEqual(j.owner(id(2))[3],(0,0,0,4))
    slot=next(i for i,c in enumerate(host.state[id(1)].cells[:9]) if c is not None and c.item==BALL)
    req=ThrowRequest(id(400),id(1),reg.world,'Articuno',id(20),slot,2300)
    p,_,_=j.reserve_throw(host,req);scope=start(p,req.session,req.tick,False)
    mode=CaptureStageScope(UUID(scope.deployment),UUID(scope.world)).fields()
    seat=Seat(next(k for k,v in candidate_policy(ROSTER).items() if v.realm=='Articuno'),9,h(canon(mode)),'b'*64,'c'*64,'d'*64)
    host.projected=Binding(seat,id(402),id(403))
    with self.assertRaises(ValueError):j.start_throw(host,req.nonce)
    j.bind_paid_throw_target(host,req.nonce,scope,host.projected)
    with self.assertRaises(ValueError):j.bind_paid_throw_target(host,req.nonce,scope,replace(host.projected,entity=id(405)))
    # Independent host now asserting a new target does not change immutable preparation.
    host.projected=replace(host.projected,entity=id(405))
    with self.assertRaises(ValueError):j.bind_paid_throw_target(host,req.nonce,scope,host.projected)
    host.projected=replace(host.projected,entity=id(402));f.start(scope,tag(scope),req.tick)
    host.throw=ThrowStarted(req.nonce,id(401),id(402),id(403),2301,'a'*64);self.before_start_throw(j,host,p,scope);j.start_throw(host,req.nonce)
    with self.assertRaises(PermissionError):j.recover_throw(host,req.nonce)
    finish(p,'ball_throw',scope,2301,slot,throw=True,restart=True)
    self.assertEqual(j.owner(id(1))[3],(0,0,0,3));self.assertEqual(j.owner(id(2))[3],(0,0,0,4))
    self.after_first_throw(f,j,host,scope,rev,tag,settle_tag)
    slot=next(i for i,c in enumerate(host.state[id(2)].cells[:9]) if c is not None and c.item==BALL)
    req=ThrowRequest(id(410),id(2),reg.world,'Articuno',id(22),slot,2400)
    p,_,_=j.reserve_throw(host,req);scope=start(p,req.session,req.tick,False)
    host.projected=Binding(seat,id(411),id(412));j.bind_paid_throw_target(host,req.nonce,scope,host.projected);f.start(scope,tag(scope),req.tick)
    host.throw=ThrowStarted(req.nonce,id(413),id(414),id(412),2401,'a'*64);self.before_start_throw(j,host,p,scope)
    with self.assertRaises(ValueError):j.start_throw(host,req.nonce)
    self.assertEqual(f.outstanding(id(2))[1],'quarantined');self.assertEqual(j.owner(id(2))[3],(0,0,0,4))
    host.throw=replace(host.throw,nativeOriginal=id(411))
    with self.assertRaises(ValueError):j.start_throw(host,req.nonce)
    self.after_final(j,host,nodes,start,finish)
   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
