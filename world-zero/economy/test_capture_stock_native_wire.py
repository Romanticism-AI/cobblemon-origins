import unittest
from dataclasses import replace
from uuid import UUID
from hmac import digest
from capture_ball_economy_review import *
from capture_stock_native_wire import DOMAIN,expected_fields,inventory_digest,verify

def id(n):return str(UUID(int=n))
class WireTest(unittest.TestCase):
 def test_exact_order_and_native_identity(self):
  registry=StockRegistry(id(2),GEOMETRY,COBBLEMON,tuple((item,str(i+1)*64) for i,item in enumerate(ITEMS)),True)
  cells=[None]*41;cells[3]=Cell(BALL,registry.get(BALL),2,True)
  before=Snapshot(id(1),id(2),'Articuno',3,1,1,2,id(8),tuple(cells),(0,0,0,2))
  cells[3]=replace(cells[3],count=1);after=replace(before,cells=tuple(cells),credits=(0,0,0,1),revision=3,last_nonce=id(9))
  args=(registry,'ball_throw',b'canonical order',before,after);scope=dict(session=id(3),tick=5,selected=3);m=expected_fields(*args,**scope)
  m['nativeFileSha']='e'*64;raw=canon(m);key=b'k'*32;tag=digest(key,DOMAIN+raw,'sha256')
  self.assertEqual(verify(raw,tag,key,*args,**scope),'e'*64)
  for bad in ({'selected':0},{'tick':6},{'session':id(4)}):
   with self.assertRaises(ValueError):verify(raw,tag,key,*args,**{**scope,**bad})
  with self.assertRaises(ValueError):verify(raw,tag,b'z'*32,*args,**scope)
  for k,v in [('creditsBefore',[0,0,0,10]),('geometry','a'*64),('planSha','a'*64),('nativeFileSha','0'*64),('afterInventory','a'*64)]:
   bad=canon({**m,k:v})
   with self.assertRaises(ValueError):verify(bad,digest(key,DOMAIN+bad,'sha256'),key,*args,**scope)
  self.assertNotEqual(inventory_digest(before),inventory_digest(after))
if __name__=='__main__':unittest.main()
