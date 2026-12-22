"""Real SQLite and detached native issue/harvest/kit saved receipt chain.
Final FIELD_USE custody summary fixture signed under distinct CI verifier keys;
no native authenticated service invocation.
"""
from corrected_starter_parts import *
from corrected_starter_harvest import Journal as HarvestJournal,HIT,WIRE as HARVEST_WIRE,CONTINUATION,Continuation,fields as harvest_fields,hit_fields,event_id,Wire as HarvestWire
from corrected_starter_acquisition import Journal as IssueJournal,Wire as IssueWire
from test_corrected_starter_harvest import fixture as harvest_fixture,Host as HarvestHost,FH,U
from test_corrected_resource_markers import fixture_journal
from test_corrected_starter_kit_java import fixture as kit_fixture
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,DOMAIN as FENCE,WOODLAND
from corrected_starter_service_journal import exact_scope,CUSTODY,PAID
from tempfile import TemporaryDirectory
import unittest
from corrected_recurring_tool_repair import Journal as RecurringJournal,Request as RoutineRequest,CRAFT as ROUTINE_CRAFT,REPAIR as ROUTINE_REPAIR,fields as routine_fields,intent as routine_intent
from corrected_starter_harvest import ROUTINE,RoutineContinuation
from corrected_workshop_paid import Book as WorkshopBook,Journal as WorkshopJournal
class Host(HarvestHost):
 def exact_recurring_tool_inventory(self,*a):return self.cells
 def exact_recurring_tool_gate(self,*a):return True
 def exact_recurring_tool_frozen(self,*a):return True
 def exact_recurring_tool_saved_tick(self,*a):return self.tick
 def exact_recurring_tool_native_wire(self,*a):return self.wire
 def exact_recurring_tool_same_file(self,*a):return True
 def exact_first_kit_inventory(self,*a):return self.cells
 def exact_corrected_native_FIELD_and_kit_court(self,*a):return True
 def exact_first_kit_frozen(self,*a):return True
 def exact_first_kit_saved_tick(self,*a):return 3201
 def exact_first_kit_native_wire(self,*a):return self.wire
 def exact_first_kit_same_file(self,*a):return True
def gold(path,tag):return [json.loads(x.split(tag+' ',1)[1]) for x in Path(os.environ[path]).read_text().splitlines() if tag+' ' in x]
class Test(unittest.TestCase):
 def test_issue_three_harvests_kit_and_one_paid_native_service_join(self):
  if not os.getenv('ORIGINS_CORRECTED_STARTER_KIT_GOLDEN'):self.skipTest('native detached source files required')
  rows=list(zip(harvest_fixture(),gold('ORIGINS_CORRECTED_STARTER_HARVEST_GOLDEN','CORRECTED_STARTER_HARVEST_GOLDEN')));rows=[(x,r) for x,r in rows if x[0].sources.stage==WOODLAND and x[1].site.realm==1];self.assertEqual(len(rows),3)
  (book,t,s,doc,issue_row,issue,ip,ib),_=rows[0];kit=next((x,r) for x,r in zip(kit_fixture(),gold('ORIGINS_CORRECTED_STARTER_KIT_GOLDEN','CORRECTED_STARTER_KIT_GOLDEN')) if x[2].stage==WOODLAND);(dummy,kt,ks,*_),kr=kit
  host=Host();fh=FH();keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))};coord=b'v'*32;custody=b'k'*32;paid=b'p'*32
  def start(f,scope):
   tag=digest(keys[scope.lane],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,scope.observed);f.start(scope,tag,scope.observed)
  def settle(f,v):
   tag=digest(keys[v.plan.lane],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled')
  with TemporaryDirectory() as tmp:
   f=CorrectedOwnerFenceJournal(Path(tmp)/'f',s.world,s.deployment,s.stage,s.geometry,s.packset,keys,coord,fh);ij=IssueJournal(Path(tmp)/'issue',ib,f,b'n'*32,create=True);fh.ledger=ij
   try:
    host.cells=issue.before;ij.prepare(host,issue.request,ip);start(f,ip);ij.start(host,ip);host.cells=issue.after;host.wire=IssueWire(issue_row['raw'].encode(),bytes.fromhex(issue_row['tag']));settle(f,ij.recover(host,ip))
    mj,seat,mp=fixture_journal(Path(tmp)/'marker',book.sources.stage,'STARTER',t.site.key);hj=HarvestJournal(Path(tmp)/'harvest',book,ij,f,b'h'*32,b'z'*32,marker_journal=mj,create=True);fh.ledger=hj;hj.enroll(s.owner)
    for (book,t,s,*_),gr in rows:
     host.cells=t.inventoryBefore
     for tick in (t.hit.tick-18,t.hit.tick-9,t.hit.tick):
      q=replace(t.hit,tick=tick,event=U(99));q=replace(q,event=event_id(book,q));raw=canonical(hit_fields(book,q));w=HarvestWire(raw,digest(b'h'*32,(HIT+'\0').encode()+raw,'sha256'));hj.observe(host,q,w,s if tick==t.hit.tick else None)
     start(f,s);hj.start(host,s);host.cells=t.inventoryAfter;host.tick=t.hit.tick+1;raw=gr['raw'].encode();host.wire=HarvestWire(raw,digest(b'z'*32,(HARVEST_WIRE+'\0').encode()+raw,'sha256'));v=hj.recover(host,s);settle(f,v);hj.release(s)
    self.assertEqual(hj.custody(s.owner).uses,3);self.assertEqual(hj.custody(s.owner).stock,(0,0,3))
    wb=WorkshopBook(s.stage,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes());wj=WorkshopJournal(Path(tmp)/'workshop',wb,f,b'w'*32,create=True);j=Journal(Path(tmp)/'part',hj,wj,b'a'*32,service_keys=(custody,paid),create=True);fh.ledger=j;host.cells=kt.inventoryBefore;j.prepare(host,kt.request,ks);start(f,ks);j.start(host,ks);host.cells=kt.inventoryAfter;raw=kr['raw'].encode();host.wire=Wire(raw,digest(b'a'*32,(WIRE+'\0').encode()+raw,'sha256'));v=j.recover(host,ks);settle(f,v)
    c=j.service_custody(s.owner,KIT);self.assertEqual(c['wearBefore'],3);self.assertEqual(c['partIssueSHA'],v.receipt);self.assertEqual(kt.creditsAfter,(0,0,1))
    p=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,U(9999),'FIELD_USE',ks.revision+1,3300,3360,'d'*64)
    m=dict(scope=exact_scope(p),owner=UUID(p.owner).hex,session=UUID(p.session).hex,nonce=UUID(p.nonce).hex,prior='b'*64,realm=1,role=2,grade=0,selected=7,toolSerial=UUID(c['toolSerial']).hex,toolSha=c['toolUnitSHA'],toolIssueSha=c['toolIssueSHA'],wearBefore=3,wearAfter=12,partSha=KIT,partIssueSha=c['partIssueSHA'],beforeInv='c'*64,afterInv='d'*64,pointsBefore=1,talents=[0,0,0,0],tick=3300)
    p=replace(p,intent=h(canonical(m)));summary=dict(scope=m['scope'],actor=m['owner'],session=m['session'],nonce=m['nonce'],priorRevision=4,priorDigest=m['prior'],receiptSha=p.intent,nativeFileSha='e'*64,inventoryBeforeSha=m['beforeInv'],inventoryAfterSha=m['afterInv'],realm='articuno',role=2,xpBefore=2,xpAfter=3,levelBefore=2,levelAfter=3,routeBefore=3,routeAfter=4,pointsBefore=1,pointsAfter=2,talents=m['talents'],savedTick=m['tick'])
    sr=canonical([PAID,summary]);st=digest(paid,sr,'sha256');cr=canonical([CUSTODY,dict(marker=m,markerSha=p.intent,nativeFileSha='e'*64,summarySha=h(sr))]);ct=digest(custody,cr,'sha256');start(f,p)
    with self.assertRaises(ValueError):j.settle_starter_service(p,cr,b'X'*32,sr,st,custody,paid)
    e=j.settle_starter_service(p,cr,ct,sr,st,custody,paid);self.assertEqual(e.receiptSha,p.intent);self.assertTrue(j.durable_starter_service(p,p.intent));self.assertEqual(j.current_wear(s.owner),12)
    with self.assertRaises(ValueError):j.service_custody(s.owner,KIT)
    j.close();j=Journal(Path(tmp)/'part',hj,wj,b'a'*32,service_keys=(custody,paid));self.assertEqual(j.settle_starter_service(p,cr,ct,sr,st,custody,paid),e);self.assertTrue(j.durable_starter_service(p,p.intent));self.assertFalse(j.durable_starter_service(p,'0'*64))
    old=fh.independently_durable_lane_commit;fh.independently_durable_lane_commit=lambda x:j.durable_starter_service(x.plan,x.receipt) if x.plan.lane=='FIELD_USE' else old(x)
    settle(f,Settlement(p,e.receiptSha,e.nativeFileSha,3301));self.assertEqual(j.current_wear(s.owner),12);self.assertEqual(hj.head(s.owner).uses,12)
    cells=list(kt.inventoryAfter);cells[kt.slot]=None;host.cells=tuple(cells);fh.ledger=hj
    for tick in (5000,5009,5018):
     q=replace(t.hit,tick=tick,event=U(99),uses=12);q=replace(q,event=event_id(book,q));raw=canonical(hit_fields(book,q));w=HarvestWire(raw,digest(b'h'*32,(HIT+'\0').encode()+raw,'sha256'))
     if tick<5018:hj.observe(host,q,w);continue
     post=hj.preview(host,q,w);self.assertIsInstance(post,Continuation);hs=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.event,'HARVEST',p.revision+1,tick,tick+60,h(canonical(asdict(post))));hj.observe(host,q,w,hs)
    start(f,hs);hj.start(host,hs);host.cells=post.inventoryAfter;host.tick=5019;doc=harvest_fields(book,post,hs,host.tick);doc['nativeFileSha']='9'*64;raw=canonical(doc);host.wire=HarvestWire(raw,digest(b'z'*32,(CONTINUATION+'\0').encode()+raw,'sha256'));v=hj.recover(host,hs);settle(f,v);hj.release(hs)
    self.assertEqual(j.current_wear(s.owner),9);self.assertEqual(hj.custody(s.owner).xp,24);self.assertTrue(j.durable_starter_service(p,p.intent))
    # Further exact signed detached recurrence after first service; physical
    # inventory fixtures and durable SQL, not a native client gameplay claim.
    routine=RecurringJournal(j,b'c'*32,b'd'*32)
    def gather(clock,prior,expected,domain):
     fh.ledger=hj
     for tick in (clock,clock+9,clock+18):
      q=replace(t.hit,tick=tick,event=U(99),uses=hj.custody(s.owner).uses);q=replace(q,event=event_id(book,q));raw=canonical(hit_fields(book,q));w=HarvestWire(raw,digest(b'h'*32,(HIT+'\0').encode()+raw,'sha256'))
      if tick<clock+18:hj.observe(host,q,w);continue
      post=hj.preview(host,q,w);self.assertIsInstance(post,expected);hs=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.event,'HARVEST',prior.revision+1,tick,tick+60,h(canonical(asdict(post))));hj.observe(host,q,w,hs)
     start(f,hs);hj.start(host,hs);host.cells=post.inventoryAfter;host.tick=clock+19;doc=harvest_fields(book,post,hs,host.tick);doc['nativeFileSha']=h(str(clock).encode());raw=canonical(doc);host.wire=HarvestWire(raw,digest(b'z'*32,(domain+'\0').encode()+raw,'sha256'));v=hj.recover(host,hs);settle(f,v);hj.release(hs);return hs
    hs=gather(6000,hs,Continuation,CONTINUATION);hs=gather(7000,hs,Continuation,CONTINUATION)
    self.assertEqual(j.current_wear(s.owner),3);self.assertEqual(hj.custody(s.owner).stock,(0,0,6))
    inv=list(host.cells);spare=next(i for i,c in enumerate(inv[:36]) if i!=7 and c is not None and c.key is None);inv[spare]=None;host.cells=tuple(inv)
    def order(prior,kind,partIssue,clock,nonce):
     q=RoutineRequest(s.owner,s.world,s.deployment,s.session,U(nonce),clock,7,kind,KIT,partIssue,0,False);rr,_=routine.preview(host,q);rs=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.nonce,'TOOL_REPAIR_CRAFT' if kind=='craft' else 'TOOL_REPAIR_USE',prior.revision+1,clock,clock+60,routine_intent(routine.source,rr));routine.prepare(host,q,rs);fh.ledger=routine;start(f,rs);routine.start(host,rs);host.cells=rr.inventoryAfter;host.tick=clock+1;doc=routine_fields(routine.source,rr,rs,host.tick);doc['nativeFileSha']=h(str(clock).encode());raw=canonical(doc);domain,key=(ROUTINE_CRAFT,b'c'*32) if kind=='craft' else (ROUTINE_REPAIR,b'd'*32);host.wire=Wire(raw,digest(key,(domain+'\0').encode()+raw,'sha256'));v=routine.recover(host,rs);settle(f,v);return rr,rs,v
    rr,rs,rv=order(hs,'craft',routine.kit_source_proof(s.owner),8100,9001);self.assertEqual(rr.after,rr.before)
    inv=list(host.cells);inv[40],inv[rr.slot]=inv[rr.slot],None;host.cells=tuple(inv)
    rr,rs,rv=order(rs,'repair',rv.receipt,8200,9002);self.assertEqual(rr.after.uses,12);hj.apply_first_service(s.owner);self.assertEqual(j.current_wear(s.owner),12)
    hs=gather(9000,rs,RoutineContinuation,ROUTINE);self.assertEqual(j.current_wear(s.owner),9);self.assertEqual(hj.custody(s.owner).stock,(0,0,7));self.assertEqual(hj.custody(s.owner).xp,42)
    from corrected_starter_material_budget import MaterialBudget
    budget=MaterialBudget(hj,j,routine,wj);self.assertEqual(budget.available(s.owner,"frostpine_timber",3),3);self.assertEqual(budget.available(s.owner,"frostpine_timber",1),0);self.assertEqual(len(budget.exact_frame(s.owner,"frostpine_timber",0,0,3)),64)
    with self.assertRaises(ValueError):budget.exact_frame(s.owner,"frostpine_timber",1,0,0)
    with self.assertRaises(ValueError):budget.exact_frame(s.owner,"frostpine_timber",0,0,4)
    j.close();hj.close();mj.close();wj.close()
   finally:ij.close();f.close()
if __name__=='__main__':unittest.main()
