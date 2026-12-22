"""Real shared/Workshop SQLite practice+XP, explicitly synthetic native source fixtures."""
from dataclasses import asdict,replace
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
from hmac import digest
import json,sys,unittest
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
import corrected_workshop_paid as s
from corrected_profession_sources import WOODLAND
from field_gather_wear import material_digest
import os
import workshop_native_cas as w
from test_workshop_native_cas import eligibility
from profession_chains import canonical_pred
from corrected_owner_fence import CorrectedOwnerFenceJournal as OwnerFenceJournal,LANES,DOMAIN as SHARED,canonical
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
 def corrected_fresh_workshop_enrollment(self,*a):return True
 def eligibility(self,r,b):return eligibility(self.book,r,b)
 def exact_corrected_workshop_gate(self,*a):return self.freeze
 def exact_corrected_workshop_frozen(self,*a):return self.freeze
 def native_corrected_workshop_scope(self,p):return self.actual
 def native_corrected_workshop_wire(self,p):return self.wire
 def exact_corrected_workshop_same_file_frozen(self,*a):return self.freeze
class Test(unittest.TestCase):
 def test_exact_source_required_and_synthetic_progress_fence(self):
  graph=(WORLD/'profession_chains.json').read_bytes()
  book=s.Book(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),graph);key='stormfern_wrap';self.assertEqual(len(book.recipes),12)
  cells=[None]*41
  for q in (1,2,3):cells[q-1]=w.Cell(material_digest('stormfern_fiber',q),'stormfern_fiber',q,book.catalog['stormfern_fiber',q],8)
  zero=w.Progress((0,)*3,(0,)*9,(0,)*3,());host=Host(book,w.Snapshot(U(1),U(2),U(3),0,None,0,tuple(cells),zero))
  keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};native=b'n'*32;coord=b'c'*32;fh=FenceHost()
  with TemporaryDirectory() as d:
   fp=Path(d)/'fence';sp=Path(d)/'workshop'
   f=OwnerFenceJournal(fp,U(2),U(4),book.stage,book.geometry,book.packset,keys,coord,fh);j=s.Journal(sp,book,f,native,create=True);fh.ledger=j
   rev=0
   try:
    j.enroll(host,U(1));self.assertEqual(j.levels(U(1)),((0,0,0),(1,1,1)))
    bad=w.Request(U(90),U(1),U(2),U(3),10,key,3)
    with self.assertRaises(w.Refused):book.project(bad,host.state,host.eligibility(bad,host.state))
    for idx,q in enumerate((1,2,1,3)):
     tick=100+60*idx;r=w.Request(U(100+idx),U(1),U(2),U(3),tick,key,q);e=host.eligibility(r,host.state);p=book.project(r,host.state,e);rev+=1
     scope=s.SharedPlan(book.stage,book.geometry,book.packset,U(2),U(4),U(1),U(3),r.nonce,'WORKSHOP',rev,tick,tick+70,'d'*64)
     bx,bsha=j.basic(U(1));g=s.Gate(U(1),U(2),U(4),U(3),r.nonce,key,q,'zapdos',s.profile_sha(scope,p,bsha),bx,bsha,'e'*64,'f'*64,True,True,True)
     scope=replace(scope,intent=s.intent(book,p,e,g))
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
 def test_verified_corrected_gear_xp_combines_without_native_workshop_mutation(self):
  from corrected_gear_journal import CorrectedGearJournal,parse_plan,SCHEMA as GEAR,RECIPES
  from corrected_gear_profession_progress import CorrectedBasicGearContribution
  from corrected_owner_fence import Settlement
  graph=(WORLD/'profession_chains.json').read_bytes();book=s.Book(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),graph)
  zero=w.Progress((0,)*3,(0,)*9,(0,)*3,());host=Host(book,w.Snapshot(U(1),U(2),U(3),0,None,0,(None,)*41,zero));keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))}
  class Both(FenceHost):
   def independently_authorized_corrected_gear_plan(self,*_):return True
   def independently_durable_corrected_gear_receipt(self,*_):return True
   def independently_durable_lane_commit(self,s):
    r=self.gear.local_receipt(s.plan.nonce);return r is not None and (r.plan.owner_plan,r.receipt_sha,r.native_file,r.committed_tick)==(s.plan,s.receipt,s.native_file,s.settled_tick)
  fh=Both();native=b'n'*32;gear_key=b'g'*32
  with TemporaryDirectory() as d:
   d=Path(d);f=OwnerFenceJournal(d/'fence',U(2),U(4),book.stage,book.geometry,book.packset,keys,b'c'*32,fh)
   gear=CorrectedGearJournal(d/'gear',f,'a'*64,(WORLD/'equipment/stage33_basic_native_index.json').read_bytes(),gear_key,fh);fh.gear=gear
   bridge=CorrectedBasicGearContribution(gear,(WORLD/'equipment/stage33_basic_craft_native_index.json').read_bytes());j=s.Journal(d/'workshop',book,f,native,basic_bridge=bridge,create=True)
   try:
    j.enroll(host,U(1));self.assertEqual(j.levels(U(1)),((0,0,0),(1,1,1)))
    for rev in range(1,27):
     t=100+50*rev;scope=dict(owner=U(1),session=U(3),world=U(2),deployment=U(4),nonce=U(100+rev),stage=book.stage,geometry=book.geometry,packset=book.packset,runtime='a'*64,revision=rev,observed=t,expires=t+40)
     fp=format(300+rev,'064x');body=dict(schema=GEAR,scope=scope,lane='GEAR_CRAFT',appearance='plain',loadedVisualProfile='none',titleFingerprint=fp,craft=dict(item='origins_equipment:articuno/frostpine_fur_hood',realm='Articuno',profession='Artisan',rank=1,requestedGrade=1,actualGrade=1,outputSlot=1,serial=U(500+rev),revision=rev,tick=t,before='b'*64,after='d'*64,recipeIndex=RECIPES,outputFingerprint=fp));raw=canonical(body);p=parse_plan(raw).owner_plan
     tag=digest(keys['GEAR_CRAFT'],SHARED+b'PLAN\0'+canonical(p.body()),'sha256');f.reserve(p,tag,t);gear.reserve(raw);f.start(p,tag,t)
     wire=canonical(dict(body,nativeFileSha=format(700+rev,'064x'),committedTick=t+1));settlement=gear.commit_native(wire,digest(gear_key,(GEAR+'\0').encode()+wire,'sha256'))
     self.assertEqual(j.levels(U(1))[0][0],0 if rev==1 else 3*rev)
     f.settle(settlement,digest(keys['GEAR_CRAFT'],SHARED+b'SETTLE\0'+canonical(settlement.body()),'sha256'))
    self.assertEqual(j.levels(U(1)),((81,0,0),(4,1,1)));self.assertEqual(j.current(U(1))[2],zero);self.assertEqual(j.basic(U(1))[0],(81,0,0))
    from corrected_gear_admission import sign_earned_rank,SCHEMA as ADMISSION,RANK
    scope=dict(scope,nonce=U(127),revision=27,observed=t+50,expires=t+90);body=dict(body,scope=scope,titleFingerprint='e'*64,craft=dict(body['craft'],rank=2,serial=U(527),revision=27,tick=t+50,outputFingerprint='e'*64));raw=canonical(body);p=parse_plan(raw).owner_plan
    tag=digest(keys['GEAR_CRAFT'],SHARED+b'PLAN\0'+canonical(p.body()),'sha256');f.reserve(p,tag,p.observed);gear.reserve(raw);rank_key=b'r'*32;proof=sign_earned_rank(gear,j,raw,rank_key,p.observed)
    facts=json.loads(proof.raw);self.assertEqual((facts['professionXp'],facts['professionLevel'],facts['rank']),(81,4,2));self.assertEqual(proof.tag,digest(rank_key,(ADMISSION+'\0'+RANK+'\0').encode()+proof.raw,'sha256'))
    f.start(p,tag,p.observed+1);self.assertEqual(sign_earned_rank(gear,j,raw,rank_key,p.observed+1),proof)
   finally:j.close();gear.close();f.close()
if __name__=='__main__':unittest.main()
