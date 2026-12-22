"""Real shared/Workshop SQLite practice+XP, explicitly synthetic native source fixtures."""
from dataclasses import asdict,replace
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
from hmac import digest
import json,sys,unittest
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
import stage33_workshop_paid as s
import workshop_native_cas as w
from test_workshop_native_cas import eligibility
from profession_chains import canonical_pred
from stage33_owner_fence import OwnerFenceJournal,LANES,DOMAIN as SHARED,canonical
U=lambda x:str(UUID(int=x))
class FenceHost:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 def __init__(self,book,state):self.book=book;self.state=state;self.freeze=True
 def snapshot(self,*a):return self.state
 def fresh_enrollment_authorized(self,*a):return True
 def eligibility(self,r,b):return eligibility(self.book,r,b)
 def exact_current_workshop_gate(self,*a):return self.freeze
 def exact_workshop_frozen(self,*a):return self.freeze
 def native_workshop_scope(self,p):return self.actual
 def native_workshop_wire(self,p):return self.wire
 def exact_workshop_same_file_frozen(self,*a):return self.freeze
class Test(unittest.TestCase):
 def test_exact_source_required_and_synthetic_progress_fence(self):
  graph=(WORLD/'profession_chains.json').read_bytes()
  with self.assertRaises(w.Refused):s.Book(b'not exact stage',graph)
  data=json.loads(graph);r=next(x for x in data['recipes'] if x['id']=='stormfern_wrap');key='stormfern_wrap'
  # Explicit fixture, no claim of retained exact Stage33 archive/member.
  book=object.__new__(s.Book);book.stage=s.GEOMETRY;book.workshop=w.WORKSHOP;book.graph=w.GRAPH;book.recipes={};book.catalog={};book.xp_sources={'art':'a'*64}
  for q in (1,2,3):
   spec=w.result(data,key,q);native=w.native_output(key,q,data['items'][key]);selector=w.digest(canonical_pred(data,key,q));book.catalog[key,q]=selector
   sels=tuple(('stormfern_fiber',g,canonical_pred(data,'stormfern_fiber',g)) for g in range(q,4))
   book.recipes[key,q]=w.Recipe(key,20,'zapdos','art',q,(('stormfern_fiber',2),),sels,spec,selector,native,8+2*(q-1),8,s.PRACTICE[q],False,'b'*64,'c'*64)
   book.catalog['stormfern_fiber',q]=w.digest(canonical_pred(data,'stormfern_fiber',q))
  cells=[None]*41
  for q in (1,2,3):cells[q-1]=w.Cell(str(q)*64,'stormfern_fiber',q,book.catalog['stormfern_fiber',q],8)
  zero=w.Progress((0,)*3,(0,)*9,(0,)*3,());host=Host(book,w.Snapshot(U(1),U(2),U(3),0,None,0,tuple(cells),zero))
  keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};native=b'n'*32;coord=b'c'*32;fh=FenceHost()
  with TemporaryDirectory() as d:
   fp=Path(d)/'fence';sp=Path(d)/'workshop'
   f=OwnerFenceJournal(fp,U(2),U(4),keys,coord,fh);j=s.Journal(sp,book,f,native,create=True);fh.ledger=j
   rev=0
   try:
    j.enroll(host,U(1));self.assertEqual(j.levels(U(1)),((0,0,0),(1,1,1)))
    bad=w.Request(U(90),U(1),U(2),U(3),10,key,3)
    with self.assertRaises(w.Refused):book.project(bad,host.state,host.eligibility(bad,host.state))
    for idx,q in enumerate((1,2,1,3)):
     tick=100+60*idx;r=w.Request(U(100+idx),U(1),U(2),U(3),tick,key,q);e=host.eligibility(r,host.state);p=book.project(r,host.state,e);rev+=1
     scope=s.SharedPlan(U(2),U(4),U(1),U(3),r.nonce,'WORKSHOP',rev,tick,tick+70,'d'*64)
     bx,bsha=j.basic(U(1));g=s.Gate(U(1),U(2),U(4),U(3),r.nonce,key,q,'zapdos',s.profile_sha(scope,p,bsha),bx,bsha,'e'*64,'f'*64,True,True,True)
     scope=replace(scope,intent=s.h(s.payload(p,e,g)))
     with self.assertRaises(w.Refused):j.prepare(host,r,scope,replace(g,basic_paid_xp=(576,0,0)))
     j.prepare(host,r,scope,g);tag=digest(keys['WORKSHOP'],SHARED+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,tick);f.start(scope,tag,tick);j.start(host,scope)
     a=s.NativeScope(U(1),U(2),U(4),U(3),r.nonce,tick+1);host.actual=a;body=s.fields(book,p,e,g,scope,a.tick);body['nativeFileSha']=s.h(s.payload(p,e,g)+b'fixture-only file');raw=canonical(body);host.wire=s.Wire(raw,digest(native,s.DOMAIN+raw,'sha256'))
     host.state=p.after
     if idx==0:
      good=host.wire;host.wire=replace(good,tag=b'x'*32)
      with self.assertRaises(w.Refused):j.recover(host,scope)
      host.wire=good;host.freeze=False
      with self.assertRaises(w.Refused):j.recover(host,scope)
      host.freeze=True
     settlement=j.recover(host,scope);self.assertIsNotNone(f.outstanding(U(1)))
     if idx==0:self.assertEqual(j.levels(U(1)),((0,0,0),(1,1,1)))
     j.close();j=s.Journal(sp,book,f,native);fh.ledger=j
     self.assertEqual(j.durable(scope),settlement);self.assertEqual(j.recover(host,scope),settlement)
     seal=digest(keys['WORKSHOP'],SHARED+b'SETTLE\0'+canonical(settlement.body()),'sha256');self.assertEqual(f.settle(settlement,seal),'settled')
     if idx==1:
      bad=replace(r,nonce=U(99),grade=3,tick=tick+5)
      with self.assertRaises(w.Refused):book.project(bad,host.state,host.eligibility(bad,host.state))
    self.assertEqual(j.levels(U(1)),((46,0,0),(3,1,1)))
    self.assertEqual(j.current(U(1))[2].practice[3],4)
    self.assertEqual(j.current(U(1))[2].rank[1],4)
   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
