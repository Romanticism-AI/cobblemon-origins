"""Synthetic native receipt + actual private SQLite restart; OFF source-only."""
from stage33_cook_paid import *
from corrected_owner_fence import LANES,DOMAIN as FENCE,CorrectedOwnerFenceJournal,Plan as SharedPlan
from corrected_cook_paid import CorrectedCookJournal,fields,verify,intent,DOMAIN
from corrected_profession_sources import CorrectedSources,WOODLAND,PITH,GEOMETRY
from uuid import UUID
from tempfile import TemporaryDirectory
import unittest
import corrected_food_nodes as food
import corrected_resource_marker_journal as marker
from corrected_food_source import Book as FoodBook
from corrected_starter_harvest_source import Book as StarterBook
from test_corrected_resource_markers import marker_row,Host as MarkerHost
from test_corrected_food_nodes import Host as FoodHost,hit as food_hit,next_hit
U=lambda i:str(UUID(int=i))
def source_book():
 return CorrectedSources(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())

class FenceHost:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return (self.food if s.plan.lane=="FOOD_HARVEST" else self.ledger).durable(s.plan)==s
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
  w,d,o,s=map(U,(1,2,3,4));host=Host();fh=FenceHost();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};key=b'n'*32;other=Cell('a'*64,1,None,None)
  host.b=Snapshot(o,w,s,0,None,4,(other,)*41,Progress())
  with TemporaryDirectory() as tmp:
   f=CorrectedOwnerFenceJournal(Path(tmp)/'f',w,d,book.stage,book.geometry,book.packset,keys,b'v'*32,fh)
   terrain=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes()
   fb=FoodBook(book.stage,terrain,providers);mb=marker.Book(fb,StarterBook(book.stage,terrain,providers));site_keys=('pith_west','reedbank','ashfold');marker_seats={};mh=MarkerHost()
   mj=marker.Journal(Path(tmp)/'markers',mb,w,d,'a'*64,b'm'*32,b'r'*32,create=True)
   for site in site_keys:
    seat,row=marker_row(book.stage,'FOOD',site);tag=marker.seal(seat,b'm'*32);mj.prepare(mh,seat,tag);mj.claim(mh,seat,tag,100);mj.observe(mh,seat,tag,101)
    raw=row['raw'].encode();proof=mj.recover(mh,seat,tag,raw,digest(b'r'*32,(marker.NATIVE+'\0').encode()+raw,'sha256'));marker_seats[site]=(seat.marker,proof)
   fj=food.Journal(Path(tmp)/'food',fb,f,b'z'*32,b'h'*32,marker_journal=mj,create=True);fh.food=fj;food_host=FoodHost();p=Path(tmp)/'cook';j=CorrectedCookJournal(p,book,f,key,food=fj,create=True);fh.ledger=j
   rev=0;tick=1000
   def earn(realm,grade):
    nonlocal rev,tick
    site=fb.sites[site_keys[realm-1]];m,proof=marker_seats[site.key];food_host.inv=(None,)*41
    q=food_hit(fb,site,o,w,s,m,U(10),tick,d,proof);fj.observe(food_host,q)
    gaps=(site.minimum,) if realm==1 else ((9,) if grade==2 else (6,)) if realm==2 else (9,)*(grade-1)+(5,)*(3-grade)
    for gap in gaps[:-1]:q=next_hit(q,q.tick+gap);fj.observe(food_host,q)
    q=next_hit(q,q.tick+gaps[-1]);t=fj.preview(food_host,q);self.assertEqual(t.grade,grade);rev+=1
    scope=SharedPlan(book.stage,book.geometry,book.packset,w,d,o,s,q.event,'FOOD_HARVEST',rev,q.tick,q.tick+60,h(canonical(asdict(t))))
    self.assertEqual(fj.observe(food_host,q,scope),t);tag=digest(keys['FOOD_HARVEST'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256')
    f.reserve(scope,tag,q.tick);f.start(scope,tag,q.tick);fj.start(food_host,scope);food_host.tick=q.tick+1;food_host.inv=t.inventory_after
    doc=food.fields(t,scope,food_host.tick);doc['nativeFileSha']=h(canonical(doc)+b'food fixture only');raw=canonical(doc);food_host.wire=food.Wire(raw,digest(b'z'*32,food.DOMAIN+raw,'sha256'));v=fj.recover(food_host,scope)
    tag=digest(keys['FOOD_HARVEST'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled');fj.release(scope);tick=q.tick+site.regrow+1

   try:
    j.enroll(host,o)
    for i,(realm,q) in enumerate([(1,1),(2,1),(2,2),(3,1),(3,2),(3,3),(3,3)],1):
     v=book.cook.recipes[realm,q];r=Request(o,w,s,U(10000+i),tick,realm,q);g=Gate(r,j.available_food(o).evidence_sha,'c'*64,'d'*64,True,True,True);cells=list(host.b.cells);cells[2]=Cell(v.raw,v.cost+1,None,None);cells[17]=Cell(v.raw,v.cost,None,None);cells[25]=Cell(v.raw,v.cost,None,None);cells[40]=Cell(v.raw,v.cost,None,None)
     host.b=replace(host.b,cells=tuple(cells));t=project(book.cook,r,host.b,g);self.assertEqual(t.slot,17);self.assertEqual(t.after.cells[:17],t.before.cells[:17]);self.assertEqual(t.after.cells[18:],t.before.cells[18:]);self.assertEqual(t.after.cells[17],Cell(v.food,1,None,None))
     scope=SharedPlan(book.stage,book.geometry,book.packset,w,d,o,s,r.nonce,'COOK',rev+1,r.tick,r.tick+60,intent(book,t))
     # Actual valid stack + native gate without released paid stock is refused.
     self.assertEqual(j.available_food(o).count(realm,q),0)
     with self.assertRaises(ValueError):j.prepare(host,r,scope,g)
     for _ in range(v.cost):earn(realm,q)
     self.assertEqual(j.available_food(o).count(realm,q),v.cost)
     if realm==3 and q==3:
      # Other native raw grade can exist, but credits cannot be substituted.
      wrong=book.cook.recipes[3,2];wr=replace(r,quality=2,tick=tick);wg=replace(g,request=wr,custody_sha=j.available_food(o).evidence_sha);previous=host.b
      wc=list(previous.cells);wc[17]=Cell(wrong.raw,wrong.cost,None,None);host.b=replace(previous,cells=tuple(wc));wt=project(book.cook,wr,host.b,wg);wp=SharedPlan(book.stage,book.geometry,book.packset,w,d,o,s,wr.nonce,'COOK',rev+1,tick,tick+60,intent(book,wt))
      with self.assertRaises(ValueError):j.prepare(host,wr,wp,wg)
      host.b=previous
     # The prior zero-stock custody digest remains stale even after earning.
     with self.assertRaises(ValueError):j.prepare(host,r,scope,g)
     r=replace(r,tick=tick);g=replace(g,request=r,custody_sha=j.available_food(o).evidence_sha);t=project(book.cook,r,host.b,g);rev+=1
     scope=SharedPlan(book.stage,book.geometry,book.packset,w,d,o,s,r.nonce,'COOK',rev,r.tick,r.tick+60,intent(book,t));j.prepare(host,r,scope,g);tag=digest(keys['COOK'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,r.tick);f.start(scope,tag,r.tick);j.start(host,scope)
     old=j.level(o);host.b=t.after;host.tick=r.tick+1;m=fields(book,t,scope,host.tick);m['nativeFileSha']=h(payload(t)+b'synthetic fixture');raw=canonical(m);host.wire=Wire(raw,digest(key,DOMAIN+raw,'sha256'));good=host.wire
     if i==1:
      host.wire=replace(good,tag=b'X'*32)
      with self.assertRaises(ValueError):j.recover(host,scope)
      host.wire=good;host.frozen=False
      with self.assertRaises(ValueError):j.recover(host,scope)
      host.frozen=True
     settle=j.recover(host,scope);self.assertEqual(j.level(o),old);j.close();j=CorrectedCookJournal(p,book,f,key,food=fj);fh.ledger=j;self.assertEqual(j.recover(host,scope),settle)
     settle_tag=digest(keys['COOK'],FENCE+b'SETTLE\0'+canonical(settle.body()),'sha256');self.assertEqual(f.settle(settle,settle_tag),'settled');self.assertEqual(j.available_food(o).count(realm,q),0);tick=r.tick+10
    self.assertEqual(j.level(o),(86,4,(1,2,3)))
    # Durable source tampering cannot recreate consumed food credit.
    row=fj.db.execute("SELECT nonce,phase FROM orders ORDER BY rowid LIMIT 1").fetchone();fj.db.execute("UPDATE orders SET phase='COMMITTED' WHERE nonce=?",(row[0],))
    with self.assertRaises(ValueError):j.available_food(o)
    fj.db.execute("UPDATE orders SET phase=? WHERE nonce=?",(row[1],row[0]));self.assertEqual(j.available_food(o).units,(0,)*6)
    foreign=CorrectedOwnerFenceJournal(Path(tmp)/"other",w,d,PITH,GEOMETRY[PITH],book.packset,keys,b"v"*32,fh)
    try:
     with self.assertRaises(ValueError):CorrectedCookJournal(p,book,foreign,key)
    finally:foreign.close()
   finally:j.close();fj.close();mj.close();f.close()
 def test_reject_wrong_quality_and_offhand_and_unauth(self):
  book=source_book();o,w,s=map(U,(1,2,3));r=Request(o,w,s,U(9),100,3,3);g=Gate(r,'b'*64,'c'*64,'d'*64,True,True,True);v=book.cook.recipes[3,3];cells=[None]*41;cells[0]=Cell(book.cook.recipes[3,2].raw,3,None,None);cells[40]=Cell(v.raw,3,None,None);b=Snapshot(o,w,s,0,None,0,tuple(cells),Progress())
  with self.assertRaises(ValueError):project(book.cook,r,b,g)
  cells[0]=Cell(v.raw,3,None,None);b=replace(b,cells=tuple(cells))
  with self.assertRaises(ValueError):project(book.cook,r,b,replace(g,earned_native_source=False))
  with self.assertRaises(ValueError):project(book.cook,replace(r,realm=2),b,g)
if __name__=='__main__':unittest.main()
