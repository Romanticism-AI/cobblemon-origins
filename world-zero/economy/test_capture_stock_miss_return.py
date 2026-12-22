"""Real prior stock debit, exact native return credit with synthetic signed pickup."""
from dataclasses import replace,asdict
from hmac import digest
import json
from pathlib import Path
from test_capture_stock_v2_journal import V2Test,V2Host,id,NativeWire,NativeScope,FencePlan
from capture_stock_miss_return_journal import CaptureSupplyWithMissReturn
from capture_stock_miss_return import Request,miss_fields,fields,MISS,DOMAIN
from capture_ball_economy_review import canon,h,BALL,APR
from capture_supply_journal import nonce
class ReturnHost(V2Host):
 def exact_projected_miss_pickup(self,p,paid):return self.freeze
 def exact_started_miss_pickup(self,p,scope):return self.freeze
 def native_miss_scope(self,p):return self.miss_scope
 def native_miss_token(self,p):return self.miss
 def native_miss_return_wire(self,p):return self.return_wire
 def native_miss_return_frozen(self,*a):return self.freeze
class ReturnTest(V2Test):
 ledger_cls=CaptureSupplyWithMissReturn;host_cls=ReturnHost;extra_keys=(b'm'*32,b'r'*32)
 def after_first_throw(self,f,j,host,prior,rev,tag,settle_tag):
  owner=prior.owner;paid=j.durable_paid_throw(prior);s=host.state[owner]
  slot=next(i for i,c in enumerate(s.cells[:36]) if c is not None and c.item==BALL)
  req=Request(id(500),owner,prior.world,s.realm,prior.session,prior.nonce,id(501),2310,2320,2380,slot,slot,'c'*64,'d'*64)
  p=j.prepare_miss_return(host,req,prior);rev[owner]+=1
  scope=FencePlan(prior.world,prior.deployment,owner,prior.session,req.nonce,'CAPTURE_STOCK',rev[owner],req.observed,req.expires,h(canon(asdict(p))))
  f.reserve(scope,tag(scope),req.observed);f.start(scope,tag(scope),req.observed);j.start_miss_return(host,req.nonce,scope)
  tick=2321;host.miss_scope=NativeScope(owner,prior.world,req.nonce,prior.session,tick,slot)
  raw=canon([MISS,miss_fields(p,paid,tick)]);host.miss=NativeWire(raw,digest(self.extra_keys[0],raw,'sha256'))
  native=fields(host.reg,p,scope,tick,h(raw));native['nativeFileSha']=h(b'synthetic returned physical file');data=canon(native);host.return_wire=NativeWire(data,digest(self.extra_keys[1],DOMAIN+data,'sha256'))
  # Before actual native pickup, credit is not restored.
  with self.assertRaises(ValueError):j.recover_miss_return(host,req.nonce,scope)
  host.state[owner]=p.after
  wrong=json.loads(raw);wrong[1]['projectile']=id(999).replace('-','');bad=canon(wrong);good=host.miss
  host.miss=NativeWire(bad,digest(self.extra_keys[0],bad,'sha256'))
  with self.assertRaises(ValueError):j.recover_miss_return(host,req.nonce,scope)
  self.assertEqual(j.owner(owner)[3],(0,0,0,3));host.miss=good
  settled=j.recover_miss_return(host,req.nonce,scope);self.assertEqual(j.durable_miss_return(scope),settled);self.assertEqual(j.recover_miss_return(host,req.nonce,scope),settled)
  reopened=self.ledger_cls(j.db.execute('PRAGMA database_list').fetchone()[2],j.review,j.registry,f,j._native_key,j._stock_native_key,j._throw_native_key,*self.extra_args(Path(j.db.execute('PRAGMA database_list').fetchone()[2]).parent))
  try:self.assertEqual(reopened.durable_miss_return(scope),settled)
  finally:reopened.close()
  self.assertIsNotNone(f.outstanding(owner));self.assertEqual(f.settle(settled,settle_tag(settled)),'settled')
  self.assertEqual(j.owner(owner)[3],(0,0,0,4));self.assertEqual(host.state[owner].cells[slot].count,s.cells[slot].count+1)
  with self.assertRaises(ValueError):j.prepare_miss_return(host,replace(req,nonce=id(502),returnedItemEntity=id(503)),prior)

 def after_final(self,j,host,nodes,start,finish):
  owner=id(1);node=nodes[0]
  self.assertIsNone(j.harvest(host,owner,host.take(owner,node,3000,40)))
  self.assertIsNone(j.harvest(host,owner,host.take(owner,node,3008,40)))
  p=j.harvest(host,owner,host.take(owner,node,3016,40));scope=start(p,p.hit.session,p.hit.tick);j.start(host,nonce(p));finish(p,'harvest_apricorn',scope,p.hit.tick,restart=False)
  self.assertEqual(j.owner(owner)[3],(1,0,0,4))
