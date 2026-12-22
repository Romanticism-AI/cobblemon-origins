"""Synthetic native receipt + actual private SQLite restart; OFF source-only."""
from stage33_cook_paid import *
from corrected_owner_fence import LANES,DOMAIN as FENCE,CorrectedOwnerFenceJournal,Plan as SharedPlan
from corrected_cook_paid import CorrectedCookJournal,fields,verify,intent,DOMAIN
from corrected_profession_sources import CorrectedSources,WOODLAND,PITH,GEOMETRY
from uuid import UUID
from tempfile import TemporaryDirectory
import unittest
U=lambda i:str(UUID(int=i))
def source_book():
 return CorrectedSources(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())

class FenceHost:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 frozen=True
 def snapshot(self,*a):return self.b
 def corrected_fresh_cook_enrollment(self,*a):return True
 def exact_corrected_cook_gate(self,*a):return True
 def exact_corrected_cook_frozen(self,*a):return self.frozen
 def native_corrected_cook_tick(self,*a):return self.tick
 def native_corrected_cook_wire(self,*a):return self.wire
 def exact_corrected_cook_same_file_frozen(self,*a):return self.frozen
class Test(unittest.TestCase):
 def test_full_inventory_exact_food_first_paid_and_restart(self):
  book=source_book()
  with self.assertRaises(ValueError):Book(b'')
  o,w,s,d=map(U,(1,2,3,4));host=Host();fh=FenceHost();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};key=b'n'*32;other=Cell('a'*64,1,None,None)
  host.b=Snapshot(o,w,s,0,None,4,(other,)*41,Progress())
  with TemporaryDirectory() as tmp:
   f=CorrectedOwnerFenceJournal(Path(tmp)/'f',w,d,book.stage,book.geometry,book.packset,keys,b'v'*32,fh);p=Path(tmp)/'cook';j=CorrectedCookJournal(p,book,f,key,create=True);fh.ledger=j
   try:
    j.enroll(host,o)
    for i,(realm,q) in enumerate([(1,1),(2,1),(2,2),(3,1),(3,2),(3,3),(3,3)],1):
     r=Request(o,w,s,U(10+i),i*100,realm,q);g=Gate(r,'b'*64,'c'*64,'d'*64,True,True,True);v=book.cook.recipes[realm,q];cells=list(host.b.cells);cells[2]=Cell(v.raw,v.cost+1,None,None);cells[17]=Cell(v.raw,v.cost,None,None);cells[25]=Cell(v.raw,v.cost,None,None);cells[40]=Cell(v.raw,v.cost,None,None)
     host.b=replace(host.b,cells=tuple(cells));t=project(book.cook,r,host.b,g);self.assertEqual(t.slot,17);self.assertEqual(t.after.cells[:17],t.before.cells[:17]);self.assertEqual(t.after.cells[18:],t.before.cells[18:]);self.assertEqual(t.after.cells[17],Cell(v.food,1,None,None))
     scope=SharedPlan(book.stage,book.geometry,book.packset,w,d,o,s,r.nonce,'COOK',i,r.tick,r.tick+60,intent(book,t));j.prepare(host,r,scope,g);tag=digest(keys['COOK'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,r.tick);f.start(scope,tag,r.tick);j.start(host,scope)
     old=j.level(o);host.b=t.after;host.tick=r.tick+1;m=fields(book,t,scope,host.tick);m['nativeFileSha']=h(payload(t)+b'synthetic fixture');raw=canonical(m);host.wire=Wire(raw,digest(key,DOMAIN+raw,'sha256'));good=host.wire
     if i==1:
      host.wire=replace(good,tag=b'X'*32)
      with self.assertRaises(ValueError):j.recover(host,scope)
      host.wire=good;host.frozen=False
      with self.assertRaises(ValueError):j.recover(host,scope)
      host.frozen=True
     settle=j.recover(host,scope);self.assertEqual(j.level(o),old);j.close();j=CorrectedCookJournal(p,book,f,key);fh.ledger=j;self.assertEqual(j.recover(host,scope),settle)
     settle_tag=digest(keys['COOK'],FENCE+b'SETTLE\0'+canonical(settle.body()),'sha256');self.assertEqual(f.settle(settle,settle_tag),'settled')
    self.assertEqual(j.level(o),(86,4,(1,2,3)));foreign=CorrectedOwnerFenceJournal(Path(tmp)/"other",w,d,PITH,GEOMETRY[PITH],book.packset,keys,b"v"*32,fh)
    try:
     with self.assertRaises(ValueError):CorrectedCookJournal(p,book,foreign,key)
    finally:foreign.close()
   finally:j.close();f.close()
 def test_reject_wrong_quality_and_offhand_and_unauth(self):
  book=source_book();o,w,s=map(U,(1,2,3));r=Request(o,w,s,U(9),100,3,3);g=Gate(r,'b'*64,'c'*64,'d'*64,True,True,True);v=book.cook.recipes[3,3];cells=[None]*41;cells[0]=Cell(book.cook.recipes[3,2].raw,3,None,None);cells[40]=Cell(v.raw,3,None,None);b=Snapshot(o,w,s,0,None,0,tuple(cells),Progress())
  with self.assertRaises(ValueError):project(book.cook,r,b,g)
  cells[0]=Cell(v.raw,3,None,None);b=replace(b,cells=tuple(cells))
  with self.assertRaises(ValueError):project(book.cook,r,b,replace(g,earned_native_source=False))
  with self.assertRaises(ValueError):project(book.cook,replace(r,realm=2),b,g)
if __name__=='__main__':unittest.main()
