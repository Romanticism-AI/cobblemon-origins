"""All nine source beds and real SQLite final paid fixture (no game)."""
from corrected_food_nodes import *
from corrected_profession_sources import PITH,WOODLAND
from stage33_food_nodes import sites
from test_corrected_resource_markers import fixture_journal,marker_row
from corrected_owner_fence import LANES,DOMAIN as FENCE
from tempfile import TemporaryDirectory
from uuid import UUID
import unittest
U=lambda i:str(UUID(int=i))
def source_book():
 return Book(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())

class FH:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 frozen=True;inv=(None,)*41
 def exact_corrected_native_food_hit(self,*a):return True
 def native_corrected_food_hit_wire(self,q):
  raw=canonical(hit_fields(q));return Wire(raw,digest(b"h"*32,HIT_DOMAIN+raw,"sha256"))
 def native_corrected_food_inventory(self,*a):return self.inv,0
 def exact_corrected_food_frozen(self,*a):return self.frozen
 def native_corrected_food_saved_tick(self,*a):return self.tick
 def native_corrected_food_wire(self,*a):return self.wire
 def exact_corrected_food_same_file_frozen(self,*a):return self.frozen
def hit(book,site,owner,world,session,marker,event,tick,deployment=U(5),markerProof="f"*64):
 q=Hit(book.sources.stage,book.sources.geometry,book.sources.packset,book.identity,deployment,markerProof,event_id(book.sources.stage,book.sources.geometry,owner,site.key,marker,tick),owner,world,session,site.key,marker,site.realm,tick,0,'a'*64,True,True,True,True,'EMPTY');return replace(q,native_sha=h(canonical(hit_fields(q))))
def next_hit(q,tick,owner=None):
 owner=owner or q.owner;q=replace(q,event=event_id(q.stage,q.geometry,owner,q.site,q.marker,tick),owner=owner,tick=tick);return replace(q,native_sha=h(canonical(hit_fields(q))))
class Test(unittest.TestCase):
 def test_nine_site_rhythm_and_full_inventory(self):
  book=source_book();self.assertEqual(len(sites()),9)
  self.assertEqual([sum(x.realm==i for x in sites().values()) for i in (1,2,3)],[2,3,4])
  o,w,s,m=map(U,(1,2,3,4))
  for i,site in enumerate(sites().values()):
   q=hit(book,site,o,w,s,m,U(10+i),100);n=transition(site,Node(),q);self.assertEqual(n.lease,100+site.lease)
   with self.assertRaises(ValueError):transition(site,n,next_hit(q,109,U(91)))
   with self.assertRaises(ValueError):transition(site,n,next_hit(q,101))
   q=next_hit(q,109)
   if site.realm==3:n=transition(site,n,q);self.assertEqual(n.quality,2);self.assertEqual(n.lease,109+site.lease);q=next_hit(q,118)
   with self.assertRaises(ValueError):transition(site,n,q,(Cell('f'*64,1,None,None),)*41,0)
   result=transition(site,n,q,(None,)*41,0);self.assertEqual(result.grade,site.realm);self.assertEqual(result.after.due,q.tick+site.regrow);self.assertEqual(result.inventory_after[0],Cell(fingerprint(texts(site.realm,site.realm)[0]),1,None,None))
 def test_durable_shared_food_restart_and_release(self):
  book=source_book();o,s=map(U,(3,4));seat,mr=marker_row(book.sources.stage,"FOOD","ashfold");w,d,m=seat.world,seat.deployment,seat.marker;host=Host();fh=FH();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};key=b'n'*32
  with TemporaryDirectory() as tmp:
   f=OwnerFenceJournal(Path(tmp)/'f',w,d,book.sources.stage,book.sources.geometry,book.sources.packset,keys,b'v'*32,fh);p=Path(tmp)/'food';mj,seat,mp=fixture_journal(Path(tmp)/'markers',book.sources.stage,'FOOD','ashfold');j=Journal(p,book,f,key,b"h"*32,marker_journal=mj,create=True);fh.ledger=j;site=book.sites['ashfold']
   try:
    q=hit(book,site,o,w,s,m,U(10),100,d,mp);self.assertEqual(j.observe(host,q).hits,1)
    with self.assertRaises(ValueError):j.observe(host,q)
    q=next_hit(q,109);self.assertEqual(j.observe(host,q).quality,2)
    q=next_hit(q,118);t=j.preview(host,q);scope=Plan(book.sources.stage,book.sources.geometry,book.sources.packset,w,d,o,s,q.event,'FOOD_HARVEST',1,q.tick,q.tick+60,h(canonical(asdict(t))));self.assertEqual(j.observe(host,q,scope),t)
    tag=digest(keys['FOOD_HARVEST'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,q.tick);f.start(scope,tag,q.tick);j.start(host,scope)
    host.tick=119;host.inv=t.inventory_after;doc=fields(t,scope,119);doc['nativeFileSha']='b'*64;raw=canonical(doc);host.wire=Wire(raw,digest(key,DOMAIN+raw,'sha256'));v=j.recover(host,scope);self.assertEqual(j.node(site.key).due,958)
    with self.assertRaises(ValueError):j.release(scope)
    j.close();j=Journal(p,book,f,key,b"h"*32,marker_journal=mj);fh.ledger=j;self.assertEqual(j.recover(host,scope),v);tag=digest(keys['FOOD_HARVEST'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled');self.assertEqual(j.release(scope),v)
    with self.assertRaises(ValueError):j.observe(host,next_hit(q,957))
    self.assertEqual(j.observe(host,next_hit(q,958)).hits,1)
   finally:j.close();f.close();mj.close()
if __name__=='__main__':unittest.main()
