"""All starter Wrap/Rivet/Fitting custody from actual detached native receipts.
Final FIELD_USE native-signature fixture uses CI independent public verifier.
"""
from corrected_starter_parts import *
from corrected_starter_harvest import Journal as HarvestJournal,HIT,WIRE as HARVEST_WIRE,hit_fields,event_id,Wire as HarvestWire
from corrected_starter_acquisition import Journal as IssueJournal,Wire as IssueWire
from corrected_workshop_paid import Journal as WorkshopJournal,NativeScope,Wire as WorkshopWire,DOMAIN as WORKSHOP_DOMAIN
from test_corrected_starter_harvest import fixture as harvest_fixture,Host as HarvestHost,FH,U
from test_corrected_starter_workshop_java import fixture as workshop_fixture
from test_corrected_resource_markers import fixture_journal
from test_corrected_starter_service_acquisition import gold
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,DOMAIN as FENCE,WOODLAND
from corrected_starter_service_journal import exact_scope,CUSTODY,PAID
from test_workshop_native_cas import eligibility
from tempfile import TemporaryDirectory
from corrected_recurring_tool_repair import Journal as RecurringJournal,Request as RoutineRequest,REPAIR as ROUTINE_REPAIR,fields as routine_fields,intent as routine_intent
from corrected_starter_harvest import Continuation,RoutineContinuation,CONTINUATION,ROUTINE,fields as harvest_fields
from corrected_workshop_paid import Gate,profile_sha,intent as workshop_intent,fields as workshop_fields
import workshop_native_cas as native
import unittest
class Host(HarvestHost):
 def exact_recurring_tool_inventory(self,*a):return self.cells
 def exact_recurring_tool_gate(self,*a):return True
 def exact_recurring_tool_frozen(self,*a):return True
 def exact_recurring_tool_saved_tick(self,*a):return self.tick
 def exact_recurring_tool_native_wire(self,*a):return self.wire
 def exact_recurring_tool_same_file(self,*a):return True
 def snapshot(self,*a):return self.state
 def corrected_fresh_workshop_enrollment(self,*a):return True
 def exact_corrected_workshop_gate(self,*a):return True
 def exact_corrected_workshop_frozen(self,*a):return True
 def native_corrected_workshop_scope(self,*a):return self.actual
 def native_corrected_workshop_wire(self,*a):return self.ww
 def exact_corrected_workshop_same_file_frozen(self,*a):return True
 def eligibility(self,r,b):return eligibility(self.book,r,b,issued_herbal_tool=self.realm==2,herbal_wear=self.wear,ordinary_herbal_tool=self.realm==2,issued_mining_tool=self.realm==3,mining_wear=self.wear)
class Test(unittest.TestCase):
 def test_two_other_realms_earned_repair_receipts(self):
  if not os.getenv('ORIGINS_CORRECTED_STARTER_WORKSHOP_GOLDEN'):self.skipTest('native detached actual first Workshop outputs required')
  hr=list(zip(harvest_fixture(),gold('ORIGINS_CORRECTED_STARTER_HARVEST_GOLDEN','CORRECTED_STARTER_HARVEST_GOLDEN')));wr=list(zip(workshop_fixture(),gold('ORIGINS_CORRECTED_STARTER_WORKSHOP_GOLDEN','CORRECTED_STARTER_WORKSHOP_GOLDEN')))
  keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))};coord=b'v'*32;custody=b'k'*32;paid=b'p'*32
  def start(f,s):
   tag=digest(keys[s.lane],FENCE+b'PLAN\0'+canonical(s.body()),'sha256');f.reserve(s,tag,s.observed);f.start(s,tag,s.observed)
  def settle(f,v):
   tag=digest(keys[v.plan.lane],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled')
  for realm in (2,3):
   rows=[(x,r) for x,r in hr if x[0].sources.stage==WOODLAND and x[1].site.realm==realm];crafts=[(x,r) for x,r in wr if x[0].stage==WOODLAND and x[-1]==realm];self.assertEqual(len(rows),3 if realm==2 else 4);self.assertEqual(len(crafts),1 if realm==2 else 2)
   (book,t,s,doc,issue_row,issue,ip,ib),_=rows[0];(wb,wp,we,wg,ws,*_),_=crafts[0]
   host=Host();fh=FH();host.book=wb;host.realm=realm;host.wear=3 if realm==2 else 0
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
     self.assertEqual(hj.custody(s.owner).uses,host.wear)
     wj=WorkshopJournal(Path(tmp)/'workshop',wb,f,b'w'*32,create=True);fh.ledger=wj;host.state=wp.before;wj.enroll(host,s.owner)
     for (wb,wp,we,wg,ws,*_),gr in crafts:
      self.assertEqual(host.state,wp.before);wj.prepare(host,wp.request,ws,wg);start(f,ws);wj.start(host,ws);host.state=wp.after;host.actual=NativeScope(ws.owner,ws.world,ws.deployment,ws.session,ws.nonce,wp.request.tick+1);raw=gr['raw'].encode();host.ww=WorkshopWire(raw,digest(b'w'*32,WORKSHOP_DOMAIN+raw,'sha256'));v=wj.recover(host,ws);settle(f,v)
     j=Journal(Path(tmp)/'part',hj,wj,b'a'*32,service_keys=(custody,paid),create=True);part=wp.after.cells[wp.output_slot].native_unit_sha;c=j.service_custody(s.owner,part);self.assertEqual(c['wearBefore'],host.wear);self.assertEqual(c['partIssueSHA'],v.receipt)
     p=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,U(9999),'FIELD_USE',ws.revision+1,5500,5560,'d'*64);new=host.wear+(8 if realm==2 else 10)
     m=dict(scope=exact_scope(p),owner=UUID(p.owner).hex,session=UUID(p.session).hex,nonce=UUID(p.nonce).hex,prior='b'*64,realm=realm,role=2,grade=1,selected=7,toolSerial=UUID(c['toolSerial']).hex,toolSha=c['toolUnitSHA'],toolIssueSha=c['toolIssueSHA'],wearBefore=host.wear,wearAfter=new,partSha=part,partIssueSha=c['partIssueSHA'],beforeInv='c'*64,afterInv='d'*64,pointsBefore=1,talents=[0,0,0,0],tick=5500);p=replace(p,intent=h(canonical(m)))
     summary=dict(scope=m['scope'],actor=m['owner'],session=m['session'],nonce=m['nonce'],priorRevision=4,priorDigest=m['prior'],receiptSha=p.intent,nativeFileSha='e'*64,inventoryBeforeSha=m['beforeInv'],inventoryAfterSha=m['afterInv'],realm='zapdos' if realm==2 else 'moltres',role=2,xpBefore=2,xpAfter=3,levelBefore=2,levelAfter=3,routeBefore=3,routeAfter=4,pointsBefore=1,pointsAfter=2,talents=m['talents'],savedTick=m['tick'])
     sr=canonical([PAID,summary]);st=digest(paid,sr,'sha256');cr=canonical([CUSTODY,dict(marker=m,markerSha=p.intent,nativeFileSha='e'*64,summarySha=h(sr))]);ct=digest(custody,cr,'sha256');start(f,p)
     e=j.settle_starter_service(p,cr,ct,sr,st,custody,paid);self.assertTrue(j.durable_starter_service(p,p.intent));self.assertEqual(j.current_wear(p.owner),new)
     with self.assertRaises(ValueError):j.service_custody(s.owner,part)
     j.close();j=Journal(Path(tmp)/'part',hj,wj,b'a'*32,service_keys=(custody,paid));self.assertEqual(j.settle_starter_service(p,cr,ct,sr,st,custody,paid),e);self.assertTrue(j.durable_starter_service(p,p.intent))
     old=fh.independently_durable_lane_commit;fh.independently_durable_lane_commit=lambda x:j.durable_starter_service(x.plan,x.receipt) if x.plan.lane=='FIELD_USE' else old(x)
     settle(f,Settlement(p,e.receiptSha,e.nativeFileSha,5501));hj.apply_first_service(s.owner)
     host.cells=tuple(None if i==wp.output_slot or c is None else Cell(c.native_unit_sha,c.count,c.key,c.grade) for i,c in enumerate(wp.after.cells))
     routine=RecurringJournal(j,b'c'*32,b'd'*32)
     last_harvest={}
     def gather(clock,prior,expected,domain):
      fh.ledger=hj;head=hj.custody(s.owner)
      if None not in host.cells[:36]:
       inv=list(host.cells);spare=next(i for i,c in enumerate(inv[:36]) if i!=7 and c is not None and c.key is None);inv[spare]=None;host.cells=tuple(inv)
      for tick in (clock,clock+9,clock+18):
       q=replace(t.hit,tick=tick,event=U(99),uses=head.uses);q=replace(q,event=event_id(book,q));raw=canonical(hit_fields(book,q));wire=HarvestWire(raw,digest(b'h'*32,(HIT+'\0').encode()+raw,'sha256'))
       if tick<clock+18:hj.observe(host,q,wire);continue
       order=hj.preview(host,q,wire);self.assertIsInstance(order,expected);hs=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.event,'HARVEST',prior.revision+1,tick,tick+60,h(canonical(asdict(order))));hj.observe(host,q,wire,hs)
      start(f,hs);hj.start(host,hs);host.cells=order.inventoryAfter;host.tick=clock+19;doc=harvest_fields(book,order,hs,host.tick);doc['nativeFileSha']=h(f'{realm}:{clock}'.encode());last_harvest.clear();last_harvest.update(doc);raw=canonical(doc);host.wire=HarvestWire(raw,digest(b'z'*32,(domain+'\0').encode()+raw,'sha256'));v=hj.recover(host,hs);settle(f,v);hj.release(hs);return hs
     hs=p
     for time in (6500,7500,8500):hs=gather(time,hs,Continuation,CONTINUATION)
     wear=2 if realm==2 else 1;self.assertEqual(j.current_wear(s.owner),wear);host.wear=wear
     def craft(key,clock,nonce,prior):
      current=wj.current(s.owner);cells=tuple(None if c is None else native.Cell(c.digest,c.key,c.grade,None if c.key is None else wb.catalog[c.key,c.grade],c.count) for c in host.cells)
      if None not in cells[:36]:
       buf=list(cells);spare=next(i for i,c in enumerate(buf[:36]) if i!=7 and c is not None and c.key is None);buf[spare]=None;cells=tuple(buf)
      host.state=native.Snapshot(s.owner,s.world,s.session,*current[:2],7,cells,current[2]);req=native.Request(U(nonce),s.owner,s.world,s.session,clock,key,1);elig=host.eligibility(req,host.state);res=wb.project(req,host.state,elig)
      sc=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,req.nonce,'WORKSHOP',prior.revision+1,clock,clock+60,'d'*64);basic,src=wj.basic(s.owner);credit=routine.material_budget.workshop_input(s.owner,res);gate=Gate(s.owner,s.world,s.deployment,s.session,req.nonce,key,1,res.recipe.realm,profile_sha(sc,res,src),basic,src,credit,'f'*64,True,True,True);sc=replace(sc,intent=workshop_intent(wb,res,elig,gate))
      fh.ledger=wj;wj.prepare(host,req,sc,gate);start(f,sc);wj.start(host,sc);host.state=res.after;host.actual=NativeScope(sc.owner,sc.world,sc.deployment,sc.session,sc.nonce,clock+1);doc=workshop_fields(wb,res,elig,gate,sc,clock+1);doc['nativeFileSha']=h(f'{realm}:{clock}'.encode());raw=canonical(doc);host.ww=WorkshopWire(raw,digest(b'w'*32,WORKSHOP_DOMAIN+raw,'sha256'));v=wj.recover(host,sc);settle(f,v)
      host.cells=tuple(None if c is None else Cell(c.native_unit_sha,c.count,c.key,c.grade) for c in res.after.cells);return res,sc,v
     if realm==3:_,hs,_=craft('blackglass_rivet',9500,9001,hs)
     res,hs,paidpart=craft('stormfern_wrap' if realm==2 else 'cistern_fitting',9600,9002,hs)
     inv=list(host.cells);inv[40],inv[res.output_slot]=inv[res.output_slot],inv[40];host.cells=tuple(inv)
     from corrected_recurring_runtime_frame import frame as repair_frame,publish as repair_publish
     from corrected_profession_worker import LiveOwnerEvidence,StarterAdapters,Worker,LIVE,ACK,auth,sign,plan_doc
     cachekey=b'Z'*32;boot=U(777);raw,tag=repair_frame(routine,boot,mj.scope[2],1,9799,[s.owner],cachekey);framebody=json.loads(raw)[1]
     candidate=framebody['owners'][0]['parts'];self.assertEqual(candidate,[dict(grade=1,partSha=part,partIssue=paidpart.receipt)])
     q=RoutineRequest(s.owner,s.world,s.deployment,s.session,U(9003),9800,7,'repair',part,paidpart.receipt,1,False)
     scope=dict(stage=s.stage,geometry=s.geometry,packset=s.packset,world=s.world,deployment=s.deployment);live=LiveOwnerEvidence(scope,boot,b'R'*32)
     adapters=StarterAdapters(ij,hj,kit=j,recurring=routine);f.host=live;live.bind(adapters)
     worker=Worker(Path(tmp)/'repair-worker',adapters,f,b'R'*32,b'A'*32,explicit=True,create=True,live_evidence=live)
     from corrected_profession_runtime_views import RuntimeViews
     from corrected_profession_worker import Spool
     mailbox=Path(tmp)/'worker-views';mailbox.mkdir(mode=0o700);views=RuntimeViews(Spool(mailbox,worker),mj.scope[2],b'J'*32,recurring_key=cachekey)
     self.assertEqual([x[:3] for x in views.step(9799,[s.owner])[1]],[('starter-custody.cache','published',1),('recurring-runtime.cache','published',1)])
     def send(phase,now,request=None,plan=None,proof=None,proofTag=None):
      observed=json.loads(bytes.fromhex(proof))['tick'] if phase=='SAVED' else now
      x,mac=sign(LIVE,dict(scope=scope,phase=phase,owner=q.owner,nonce=q.nonce,request=request,plan=plan,proof=proof,proofTag=proofTag,boot=boot,observed=observed),b'R'*32)
      x,mac=worker.ingest(x,mac,now);return auth(x,mac,b'A'*32,ACK)
     req=dict(kind='TOOL_REPAIR_USE',source=routine.source,request=asdict(q),cells=[asdict(c) if c else None for c in host.cells],gate='AUTHENTICATED_NATIVE_ROUTINE_COURT')
     a=send('REQUEST',9800,request=req);self.assertEqual(a['phase'],'RESERVED');rs=plan_doc(a['plan'])
     a=send('RESERVED_FROZEN',9801,plan=rs.body());self.assertEqual(a['phase'],'STARTED')
     a=send('STARTED_FROZEN',9802,plan=rs.body());self.assertEqual(a['phase'],'DISPATCH');due=a['payload']['due'];doc=a['payload']['marker'];_,rr=routine.row(rs)
     fixture=os.getenv('ORIGINS_RECURRING_RUNTIME_NATIVE_FIXTURE_'+str(realm))
     if fixture:Path(fixture).write_bytes(canonical(dict(fields=doc,issue=json.loads(issue_row['raw']),continuation=last_harvest,service=m,before=[asdict(c) if c else None for c in rr.inventoryBefore],after=[asdict(c) if c else None for c in rr.inventoryAfter])))
     golden=os.getenv('ORIGINS_RECURRING_RUNTIME_NATIVE_GOLDEN')
     if golden:
      native_row=next(row for row in gold('ORIGINS_RECURRING_RUNTIME_NATIVE_GOLDEN','CORRECTED_RECURRING_RUNTIME_GOLDEN') if row['realm']==realm);payload=native_row["raw"].encode();seal=bytes.fromhex(native_row["tag"]);saved=json.loads(payload);saved.pop('nativeFileSha');self.assertEqual(saved,doc)
     else:
      doc['nativeFileSha']=h(f'{realm}:9801'.encode());payload=canonical(doc);seal=digest(b'd'*32,(ROUTINE_REPAIR+'\0').encode()+payload,'sha256')
     with self.assertRaises(ValueError):send('SAVED',due+1,plan=rs.body(),proof=payload.hex(),proofTag='0'*64)
     self.assertEqual(send('SAVED',due+1,plan=rs.body(),proof=payload.hex(),proofTag=seal.hex())['phase'],'SETTLED');hj.apply_first_service(s.owner);self.assertEqual([x[:3] for x in views.publish(due+1,[s.owner])],[('starter-custody.cache','published',2),('recurring-runtime.cache','published',2)]);worker.close();f.host=fh;fh.ledger=routine
     host.cells=rr.inventoryAfter;host.tick=due;hj.apply_first_service(s.owner);self.assertEqual(j.current_wear(s.owner),10 if realm==2 else 11)
     raw2,tag2=repair_frame(routine,boot,mj.scope[2],2,due+1,[s.owner],cachekey);self.assertEqual(json.loads(raw2)[1]['owners'][0]['parts'],[])
     out=os.getenv('ORIGINS_RECURRING_RUNTIME_CACHE_FIXTURE_'+str(realm))
     if out:Path(out).write_text(raw.hex()+':'+tag.hex()+'\n'+raw2.hex()+':'+tag2.hex()+'\n')
     private=Path(tmp)/'private';private.mkdir(mode=0o700);file=private/'recurring-runtime.cache';self.assertEqual(repair_publish(file,routine,boot,mj.scope[2],2,due+1,[s.owner],cachekey),len(raw2));self.assertEqual(file.read_bytes(),tag2+raw2)
     hs=gather(10500,rs,RoutineContinuation,ROUTINE);self.assertEqual(j.current_wear(s.owner),7 if realm==2 else 8);self.assertEqual(routine.material_budget.available(s.owner,'stormfern_wrap' if realm==2 else 'cistern_fitting',1),0)
     j.close();wj.close();hj.close();mj.close()
    finally:ij.close();f.close()
if __name__=='__main__':unittest.main()
