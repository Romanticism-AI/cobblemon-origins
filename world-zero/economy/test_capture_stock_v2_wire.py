"""Verify distinct post-barter credit head raw wire; fixtures only."""
from dataclasses import replace
from uuid import UUID
from hmac import digest
import unittest
from capture_ball_economy_review import *
from capture_stock_barter import credit_head,FencePlan
from capture_stock_native_wire import DOMAIN as LEGACY_DOMAIN
from capture_stock_v2_wire import fields,verify,before_head,DOMAIN,GENESIS
def id(n):return str(UUID(int=n))
class StockV2Wire(unittest.TestCase):
 def test_post_barter_recipe_and_legacy_alias_refused(self):
  registry=StockRegistry(id(99),GEOMETRY,COBBLEMON,tuple((v,str(i+1)*64) for i,v in enumerate(ITEMS)),True)
  cells=[None]*41;cells[0]=Cell(APR,registry.get(APR),4,True);cells[1]=Cell(METAL,registry.get(METAL),1,True)
  before=Snapshot(id(1),registry.world,'Articuno',3,1,1,9,id(23),tuple(cells),(4,0,1,0))
  req=Request(id(24),id(1),registry.world,'Articuno','artisan_assemble',150,True,True,True,True)
  p=plan(registry,req,before);from dataclasses import asdict
  order=canon(asdict(p));scope=FencePlan(id(99),id(100),id(1),id(2),id(24),'CAPTURE_STOCK',2,180,220,h(order))
  old=before_head(registry,before);self.assertEqual(old,credit_head(registry,before))
  m=fields(registry,req.action,order,before,p.after,scope_plan=scope,tick=190,selected=3)
  self.assertEqual(m['creditHeadBefore'],old);self.assertEqual(m['creditHeadAfter'],credit_head(registry,p.after));m['nativeFileSha']='a'*64
  raw=canon(m);key=b'k'*32;tag=digest(key,DOMAIN+raw,'sha256')
  args=(registry,req.action,order,before,p.after)
  self.assertEqual(verify(raw,tag,key,*args,scope_plan=scope,tick=190,selected=3),'a'*64)
  with self.assertRaises(ValueError):verify(raw,digest(key,LEGACY_DOMAIN+raw,'sha256'),key,*args,scope_plan=scope,tick=190,selected=3)
  with self.assertRaises(ValueError):verify(raw,tag,key,*args,scope_plan=replace(scope,deployment=id(101)),tick=190,selected=3)
  with self.assertRaises(ValueError):verify(raw,tag,key,*args,scope_plan=scope,tick=191,selected=3)
  bad=canon({**m,'creditHeadBefore':'b'*64})
  with self.assertRaises(ValueError):verify(bad,digest(key,DOMAIN+bad,'sha256'),key,*args,scope_plan=scope,tick=190,selected=3)
 def test_genesis_distinct(self):
  registry=StockRegistry(id(99),GEOMETRY,COBBLEMON,tuple((v,str(i+1)*64) for i,v in enumerate(ITEMS)),True)
  fresh=Snapshot(id(1),registry.world,'Articuno',3,1,1,0,None,tuple([None]*41),(0,0,0,0))
  self.assertEqual(before_head(registry,fresh),GENESIS)
  with self.assertRaises(ValueError):before_head(registry,replace(fresh,credits=(1,0,0,0)))
if __name__=='__main__':unittest.main()
