import unittest
from dataclasses import asdict,replace
from tempfile import TemporaryDirectory
from hmac import digest
from uuid import UUID
from capture_ball_economy_review import *
from capture_supply_journal import Hit,harvest_projection,event_id,nonce,HarvestPlan
from capture_ball_throw_journal import ThrowRequest,ThrowStarted,projection,CaptureSupplyWithThrows
from test_capture_ball_throw_journal import ThrowHost
from capture_stock_native_wire import DOMAIN,expected_fields
from capture_stock_proof_bridge import CaptureStockProofBridge,NativeWire,NativeScope

def id(n):return str(UUID(int=n))
class Host:
 def __init__(self,p,scope,action,registry,key):
  self.scope=scope;self.freeze=True;self.scope_reads=0;self.unstable=False
  vals=expected_fields(registry,action,canon(asdict(p)),p.before,p.after,session=scope.session,tick=scope.tick,selected=scope.selected)
  vals['nativeFileSha']='e'*64
  raw=canon(vals);self.wire=NativeWire(raw,digest(key,DOMAIN+raw,'sha256'))
 def native_receipt_scope(self,p):
  self.scope_reads+=1
  return replace(self.scope,selected=8) if self.unstable and self.scope_reads>1 else self.scope
 def native_receipt_wire(self,p):return self.wire
 def native_receipt_frozen(self,p,scope,file):return self.freeze
class JournalHost(ThrowHost):
 def __init__(self,registry,key):
  super().__init__(registry);self.key=key;self.scope=None;self.wire=None
 def native_receipt_scope(self,p):return self.scope
 def native_receipt_wire(self,p):return self.wire
 def native_receipt_frozen(self,p,scope,file):return True
 def make_proof(self,p,action,session,tick,slot):
  self.scope=NativeScope(p.before.owner,p.before.world,p.after.last_nonce,session,tick,slot)
  m=expected_fields(self.reg,action,canon(asdict(p)),p.before,p.after,session=session,tick=tick,selected=slot)
  m['nativeFileSha']=h(canon(asdict(p))+b' synthetic native file')
  raw=canon(m);self.wire=NativeWire(raw,digest(self.key,DOMAIN+raw,'sha256'))
 def saved_same_file(self,p):raise AssertionError('unsigned fixture bypass')
 def saved_throw_same_file(self,p,s):raise AssertionError('unsigned fixture bypass')
class BridgeTest(unittest.TestCase):
 def setUp(self):
  self.reg=StockRegistry(id(2),GEOMETRY,COBBLEMON,tuple((item,str(i+1)*64) for i,item in enumerate(ITEMS)),True);self.key=b'k'*32
  cells=[None]*41;cells[3]=Cell(BALL,self.reg.get(BALL),2,True)
  self.base=Snapshot(id(1),id(2),'Articuno',3,1,1,2,id(8),tuple(cells),(0,0,0,2))
 def test_exact_harvest(self):
  hit=Hit(event_id(id(1),'articuno_apricorn_1',id(4),100),id(1),id(2),'Articuno',id(3),'articuno_apricorn_1',id(4),100,True,True,True,True)
  p=harvest_projection(self.reg,hit,self.base,APR,0)
  scope=NativeScope(id(1),id(2),hit.nonce,id(3),100,4);host=Host(p,scope,'harvest_apricorn',self.reg,self.key);bridge=CaptureStockProofBridge(host,self.reg,self.key)
  receipt=bridge.saved_same_file(p);self.assertEqual(receipt.plan_sha,h(canon(asdict(p))));self.assertTrue(receipt.durable)
  with self.assertRaises(ValueError):bridge.saved_same_file(replace(p,next_due=p.next_due+1))
  for bad in [replace(scope,session=id(5)),replace(scope,tick=141),replace(scope,selected=8),replace(scope,nonce=id(10))]:
   host.scope=bad
   with self.assertRaises(ValueError):bridge.saved_same_file(p)
  host.scope=scope;host.freeze=False
  with self.assertRaises(ValueError):bridge.saved_same_file(p)
  host.freeze=True;host.unstable=True
  with self.assertRaises(ValueError):bridge.saved_same_file(p)
 def test_exact_throw(self):
  p=projection(self.reg,ThrowRequest(id(10),id(1),id(2),'Articuno',id(3),3,100),self.base)
  scope=NativeScope(id(1),id(2),id(10),id(3),101,3);host=Host(p,scope,'ball_throw',self.reg,self.key);bridge=CaptureStockProofBridge(host,self.reg,self.key)
  started=ThrowStarted(id(10),id(11),id(12),id(13),101,'a'*64)
  r=bridge.saved_throw_same_file(p,started);self.assertTrue(r.actualOneBallDebit);self.assertEqual(r.started,started)
  with self.assertRaises(ValueError):bridge.saved_throw_same_file(p,replace(started,actualTick=102))
  host.wire=replace(host.wire,tag=b'z'*32)
  with self.assertRaises(ValueError):bridge.saved_throw_same_file(p,started)
 def test_real_sqlite_journal_uses_same_signed_proof_family(self):
  # Deliberately fixture-only survey construction: no exact world/native
  # inventory or file claim. Real SQLite transitions and restart are exercised.
  review=object.__new__(Review);data=json.loads(SURVEY.read_bytes())
  review.survey_sha=SURVEY_SHA;review.recipe_sha=RECIPE
  review.nodes={n['id']:{**n,'realm':realm} for realm,r in data['realms'].items() for n in r['nodes']}
  host=JournalHost(self.reg,self.key);bridge=CaptureStockProofBridge(host,self.reg,self.key);owner=id(1)
  with TemporaryDirectory() as d:
   path=Path(d)/'stock';j=CaptureSupplyWithThrows(path,review,self.reg,create=True)
   try:
    j.enroll(bridge,owner)
    for i,node in enumerate([n for n in review.nodes if review.nodes[n]['realm']=='Articuno']):
     tick=100+40*i
     self.assertIsNone(j.harvest(bridge,owner,host.take(owner,node,tick,40+i)))
     self.assertIsNone(j.harvest(bridge,owner,host.take(owner,node,tick+10,40+i)))
     p=j.harvest(bridge,owner,host.take(owner,node,tick+20,40+i));j.start(bridge,nonce(p))
     action='harvest_apricorn' if p.item==APR else 'harvest_raw_copper'
     host.make_proof(p,action,p.hit.session,p.hit.tick,0)
     if i==0:
      valid=host.wire;host.wire=replace(valid,tag=b'z'*32)
      with self.assertRaises(ValueError):j.recover(bridge,nonce(p))
      self.assertEqual(j.owner(owner)[3],(0,0,0,0))
      host.wire=valid
     host.state[owner]=p.after;j.recover(bridge,nonce(p));j.recover(bridge,nonce(p))
    self.assertEqual(j.owner(owner)[3],(4,1,0,0))
    for nonce_id,action,tick in ((10,'blacksmith_refine',400),(11,'artisan_assemble',450)):
     req=Request(id(nonce_id),owner,self.reg.world,'Articuno',action,tick,True,True,True,True)
     p=j.prepare_craft(bridge,req);j.start(bridge,req.nonce)
     host.make_proof(p,action,id(20),tick+p.work_ticks,0);host.state[owner]=p.after
     j.recover(bridge,req.nonce)
    self.assertEqual(j.owner(owner)[3],(0,0,0,4))
    slot=next(i for i,c in enumerate(host.state[owner].cells[:9]) if c is not None and c.item==BALL)
    req=ThrowRequest(id(80),owner,self.reg.world,'Articuno',id(20),slot,600)
    p,_,_=j.reserve_throw(bridge,req);host.throw=ThrowStarted(req.nonce,id(84),id(85),id(86),601,'a'*64);j.start_throw(bridge,req.nonce)
    j.close();j=CaptureSupplyWithThrows(path,review,self.reg)
    host.make_proof(p,'ball_throw',req.session,601,slot);host.state[owner]=p.after
    final=j.recover_throw(bridge,req.nonce);self.assertEqual(final[3],(0,0,0,3));self.assertEqual(j.recover_throw(bridge,req.nonce),final)
   finally:j.close()
 def test_no_unsigned_bypass(self):
  p=projection(self.reg,ThrowRequest(id(10),id(1),id(2),'Articuno',id(3),3,100),self.base)
  scope=NativeScope(id(1),id(2),id(10),id(3),101,3);host=Host(p,scope,'ball_throw',self.reg,self.key)
  with self.assertRaises(ValueError):CaptureStockProofBridge(host,self.reg,b'\0'*32)
if __name__=='__main__':unittest.main()
