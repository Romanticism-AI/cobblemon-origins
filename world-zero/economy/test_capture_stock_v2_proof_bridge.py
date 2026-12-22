from dataclasses import asdict,replace
from hmac import digest
from uuid import UUID
import unittest
from capture_ball_economy_review import *
from capture_stock_barter import FencePlan
from capture_stock_proof_bridge import NativeScope,NativeWire
from capture_stock_v2_wire import fields,before_head,DOMAIN
from capture_stock_v2_proof_bridge import CaptureStockV2ProofBridge
def id(n):return str(UUID(int=n))
class Host:
 def __init__(self,reg,p,scope,fence,key):
  self.scope=scope;self.fence=fence;self.head=before_head(reg,p.before);self.started=True;self.freeze=True
  m=fields(reg,p.request.action,canon(asdict(p)),p.before,p.after,scope_plan=fence,tick=scope.tick,selected=scope.selected);m['nativeFileSha']='a'*64
  raw=canon(m);self.wire=NativeWire(raw,digest(key,DOMAIN+raw,'sha256'))
 def native_receipt_scope(self,p):return self.scope
 def native_v2_fence_plan(self,p):return self.fence
 def native_v2_prior_credit_head(self,p):return self.head
 def native_v2_shared_started(self,p,fence):return self.started
 def native_receipt_frozen(self,p,scope,file):return self.freeze
 def native_receipt_wire(self,p):return self.wire
class Bridge(unittest.TestCase):
 def test_shared_post_barter_receipt(self):
  reg=StockRegistry(id(99),GEOMETRY,COBBLEMON,tuple((v,str(i+1)*64) for i,v in enumerate(ITEMS)),True)
  cells=[None]*41;cells[0]=Cell(APR,reg.get(APR),4,True);cells[1]=Cell(METAL,reg.get(METAL),1,True)
  before=Snapshot(id(1),reg.world,'Articuno',3,1,1,9,id(23),tuple(cells),(4,0,1,0))
  req=Request(id(24),id(1),reg.world,'Articuno','artisan_assemble',150,True,True,True,True);p=plan(reg,req,before);scope=NativeScope(id(1),id(99),id(24),id(2),190,3)
  fence=FencePlan(id(99),id(100),id(1),id(2),id(24),'CAPTURE_STOCK',2,180,220,h(canon(asdict(p))))
  key=b'k'*32;host=Host(reg,p,scope,fence,key);bridge=CaptureStockV2ProofBridge(host,reg,key)
  saved=bridge.saved_same_file(p);self.assertTrue(saved.durable);self.assertEqual(saved.after.credits,(0,0,0,4))
  host.head='a'*64
  with self.assertRaises(ValueError):bridge.saved_same_file(p)
  host.head=before_head(reg,p.before);host.started=False
  with self.assertRaises(ValueError):bridge.saved_same_file(p)
  host.started=True;host.fence=replace(fence,revision=1)
  with self.assertRaises(ValueError):bridge.saved_same_file(p)
  host.fence=fence;host.freeze=False
  with self.assertRaises(ValueError):bridge.saved_same_file(p)
if __name__=='__main__':unittest.main()
