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
 def eligibility(self,r,b):return eligibility(self.book,r,b,issued_herbal_tool=self.realm==2,herbal_wear=self.wear,ordinary_herbal_tool=self.realm==2,issued_mining_tool=self.realm==3,mining_wear=self.wear,residual_fitting_eligible=getattr(self,"signature_f075_residual",False))
class Test(unittest.TestCase):
 def test_two_other_realms_earned_repair_receipts(self):
  if not os.getenv('ORIGINS_CORRECTED_STARTER_WORKSHOP_GOLDEN'):self.skipTest('native detached actual first Workshop outputs required')
  hr=list(zip(harvest_fixture(),gold('ORIGINS_CORRECTED_STARTER_HARVEST_GOLDEN','CORRECTED_STARTER_HARVEST_GOLDEN')));wr=list(zip(workshop_fixture(),gold('ORIGINS_CORRECTED_STARTER_WORKSHOP_GOLDEN','CORRECTED_STARTER_WORKSHOP_GOLDEN')))
  keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))};coord=b'v'*32;custody=b'k'*32;paid=b'p'*32
  def start(f,s):
   tag=digest(keys[s.lane],FENCE+b'PLAN\0'+canonical(s.body()),'sha256');f.reserve(s,tag,s.observed);f.start(s,tag,s.observed)
  def settle(f,v):
   tag=digest(keys[v.plan.lane],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled')
  for realm in ((3,) if os.getenv("ORIGINS_SIGNATURE_F075_FUNDED_FIXTURE") else (2,3)):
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
     def craft(key,clock,nonce,prior,grade=1):
      current=wj.current(s.owner);cells=tuple(None if c is None else native.Cell(c.digest,c.key,c.grade,None if c.key is None else wb.catalog[c.key,c.grade],c.count) for c in host.cells)
      if None not in cells[:36]:
       buf=list(cells);spare=next(i for i,c in enumerate(buf[:36]) if i!=7 and c is not None and c.key is None);buf[spare]=None;cells=tuple(buf)
      host.state=native.Snapshot(s.owner,s.world,s.session,*current[:2],7,cells,current[2]);req=native.Request(U(nonce),s.owner,s.world,s.session,clock,key,grade);elig=host.eligibility(req,host.state);res=wb.project(req,host.state,elig)
      sc=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,req.nonce,'WORKSHOP',prior.revision+1,clock,clock+60,'d'*64);basic,src=wj.basic(s.owner);credit=routine.material_budget.workshop_input(s.owner,res);gate=Gate(s.owner,s.world,s.deployment,s.session,req.nonce,key,grade,res.recipe.realm,profile_sha(sc,res,src),basic,src,credit,'f'*64,True,True,True);sc=replace(sc,intent=workshop_intent(wb,res,elig,gate))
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
     # A single read-only budget verification may reuse exact signed repair
     # edges, but not across operations, owners or any observed DB mutation.
     from unittest.mock import patch
     import sqlite3
     with patch.object(hj,'_actual_edges',wraps=hj._actual_edges) as reconstruct:
      expected=routine.material_budget.ledger(s.owner)
      self.assertEqual(reconstruct.call_count,1)
      self.assertEqual(routine.material_budget.ledger(s.owner),expected)
      self.assertEqual(reconstruct.call_count,2)
     with self.assertRaises(ValueError):
      with hj.verified_edge_read(s.owner):
       hj.db.execute('UPDATE meta SET clock=clock')
       hj._edges(s.owner)
     self.assertIsNone(hj._edge_read)
     with self.assertRaises(ValueError):
      with hj.verified_edge_read(s.owner):
       with hj.verified_edge_read(U(99999)):pass
     self.assertIsNone(hj._edge_read)
     other=sqlite3.connect(Path(tmp)/'workshop',isolation_level=None)
     try:
      # Write an actual distinct SQLite value and restore it. Even when all
      # bytes become logically equivalent, the cache cannot survive this
      # external connection's two committed changes.
      row=other.execute('SELECT rowid,scope FROM orders WHERE owner=? LIMIT 1',(s.owner,)).fetchone()
      with self.assertRaises(ValueError):
       with hj.verified_edge_read(s.owner):
        other.execute('UPDATE orders SET scope=? WHERE rowid=?',(row[1]+b' ',row[0]))
        other.execute('UPDATE orders SET scope=? WHERE rowid=?',(row[1],row[0]))
        hj._edges(s.owner)
     finally:other.close()
     self.assertIsNone(hj._edge_read)
     self.assertEqual(routine.material_budget.ledger(s.owner),expected)
     if realm==3 and os.getenv('ORIGINS_SIGNATURE_F075_FUNDED_FIXTURE'):
      # Actual independent paid copper/Workshop/repair loop. No synthetic
      # preloaded rank, no conversion of unpaid inventory or title credits.
      budget=routine.material_budget;clock=12000;counter=50000;gathers=crafts_count=repairs=0;begin_revision=hs.revision
      from corrected_starter_parts import part_digest
      initial_xp=wj.levels(s.owner)[0];initial_practice=wj.current(s.owner)[2].practice
      for cycle in range(40):
       while hj.custody(s.owner).uses>=3:
        hs=gather(clock,hs,RoutineContinuation,ROUTINE);clock+=1000;gathers+=1
       host.wear=hj.custody(s.owner).uses;stock,_=budget.ledger(s.owner)
       ore=stock.get(('blackglass_copper',3),0);q1=stock.get(('cistern_fitting',1),0);xp,levels=wj.levels(s.owner);practice=wj.current(s.owner)[2].practice;art=practice[6];smith=practice[7]
       host.signature_f075_residual=host.wear in (1,2) and any(stock.get(('cistern_fitting',g),0)>0 for g in (2,3))
       if levels[0]>=7 and q1>=1 and ore>=5 and smith>=3 and art>=3:
        for _ in range(2):
         counter+=1;_,hs,_=craft('blackglass_rivet',clock,counter,hs,3);clock+=100;crafts_count+=1
        counter+=1;_,hs,_=craft('cistern_fitting',clock,counter,hs,3);clock+=100;crafts_count+=1
        break
       if q1==0 and ore>=6:
        counter+=1;_,hs,_=craft('blackglass_rivet',clock,counter,hs,1);clock+=100;crafts_count+=1
        counter+=1;_,hs,_=craft('cistern_fitting',clock,counter,hs,1);clock+=100;crafts_count+=1
        ore-=3
       self.assertGreaterEqual(ore,3,'actual repair loop must produce three Q3 Copper per replacement fitting')
       grade=3 if art>=3 and smith>=3 else 2 if art>=1 and smith>=1 else 1
       counter+=1;_,hs,_=craft('blackglass_rivet',clock,counter,hs,grade);clock+=100;crafts_count+=1
       counter+=1;res,hs,partv=craft('cistern_fitting',clock,counter,hs,grade);clock+=100;crafts_count+=1
       inv=list(host.cells);inv[40],inv[res.output_slot]=inv[res.output_slot],inv[40];host.cells=tuple(inv);counter+=1;residual=grade>=2 and host.wear in (1,2);q=RoutineRequest(s.owner,s.world,s.deployment,s.session,U(counter),clock,7,'repair',part_digest('cistern_fitting',grade),partv.receipt,grade,residual)
       rr,_=routine.preview(host,q);rp=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.nonce,'TOOL_REPAIR_USE',hs.revision+1,clock,clock+60,routine_intent(routine.source,rr));fh.ledger=routine;routine.prepare(host,q,rp);start(f,rp);routine.start(host,rp);host.cells=rr.inventoryAfter;host.tick=clock+1;doc=routine_fields(routine.source,rr,rp,host.tick);doc['nativeFileSha']=h(f'f075-repair:{clock}'.encode());raw=canonical(doc);host.wire=HarvestWire(raw,digest(routine.repair_key,(ROUTINE_REPAIR+'\0').encode()+raw,'sha256'));v=routine.recover(host,rp);settle(f,v);hj.apply_first_service(s.owner);hs=rp;clock+=100;repairs+=1
       print(f'F075_PAID_LOOP cycle={cycle+1} artisanXp={wj.levels(s.owner)[0][0]} gather={gathers} workshop={crafts_count} repair={repairs}',flush=True)
      else:raise AssertionError('canonical F075 earned Moltres reserve/rank loop unavailable')
      stock,_=budget.ledger(s.owner);xp,levels=wj.levels(s.owner);self.assertGreaterEqual(levels[0],7);self.assertGreaterEqual(stock.get(('cistern_fitting',1),0),1);self.assertEqual(stock.get(('cistern_fitting',3),0),1);self.assertEqual(stock.get(('blackglass_rivet',3),0),1)
      print('F075_EARNED_ECONOMY '+json.dumps(dict(initialXp=initial_xp,initialPractice=initial_practice,finalXp=xp,finalPractice=wj.current(s.owner)[2].practice,levels=levels,gathers=gathers,workshopCrafts=crafts_count,repairs=repairs,savedClock=clock-12000,sharedRevisions=hs.revision-begin_revision,exactQ1Reserve=stock[('cistern_fitting',1)],exactQ3Fitting=stock[('cistern_fitting',3)],exactQ3Rivet=stock[('blackglass_rivet',3)])),flush=True)
      from signature_funded_fixture import verify_moltres_workshop_chain
      verify_moltres_workshop_chain(self,tmp,wj,s.owner,issue.request.serial)
      from corrected_lockbank_paid import Journal as LockbankJournal,Book as LockbankBook,MarkerJournal,MarkerSeat
      from corrected_frostiron_paid import Journal as CommercialJournal,Book as CommercialBook
      from corrected_profession_aggregation import CommercialRanks
      wood=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();lb=LockbankBook(s.stage,wood,providers);ls=MarkerSeat(s.world,s.deployment,s.stage,s.geometry,s.packset,'e'*64,lb.identity,U(98001),U(98002),1,100,180);lm=MarkerJournal(Path(tmp)/'f075-lockbank-marker',lb,s.world,s.deployment,'e'*64,b'L'*32,b'M'*32,create=True);lj=LockbankJournal(Path(tmp)/'f075-lockbank',lb,f,lm,ls,b'N'*32,b'O'*32,create=True);cj=CommercialJournal(Path(tmp)/'f075-commercial',CommercialBook(wood,providers),f,b'P'*32,b'Q'*32,progress=CommercialRanks(f,hj,lj,wj),create=True)
      try:
       from signature_private_economy_fixture import exercise
       exercise(self,tmp,f,wj,budget,cj,s.owner,s.session,Path(os.environ['ORIGINS_SIGNATURE_F075_FUNDED_FIXTURE']).read_bytes(),clock+1000,funded=True,family='F075')
      finally:cj.close();lj.close();lm.close()
     if realm==2 and os.getenv('ORIGINS_LOCKBANK_POSITIVE_QUOTE'):
      from corrected_lockbank_discovery import Book as DiscoveryBook,Journal as DiscoveryJournal,Observation,DOMAIN as DISCOVERY_DOMAIN
      from corrected_lockbank_issuer import Journal as PickIssuer,Request as PickRequest
      from corrected_lockbank_grade_choice import QuoteJournal,NATIVE_QUOTE,NATIVE_CONFIRM,Confirm,grades,Quote
      from corrected_starter_parts import part_digest
      clock=12000;counter=11000;budget=routine.material_budget
      for cycle in range(25):
       # Actual recurring gathers preserve Q3 quality. Each extract is an
       # independently settled native receipt; repairs consume paid Wraps.
       while hj.custody(s.owner).uses>=3:
        hs=gather(clock,hs,RoutineContinuation,ROUTINE);clock+=1000
       host.wear=hj.custody(s.owner).uses
       stock,_=budget.ledger(s.owner);fibers=sum(stock.get(('stormfern_fiber',g),0) for g in (1,2,3));wraps=sum(stock.get(('stormfern_wrap',g),0) for g in (1,2,3))
       if fibers>=6 and wraps==0:
        # two actual paid Wrap crafts, leaving >=2 earned fibers
        for k in range(2):counter+=1;_,hs,_=craft('stormfern_wrap',clock,counter,hs);clock+=1000
        break
       counter+=1;res,hs,partv=craft('stormfern_wrap',clock,counter,hs);clock+=1000
       inv=list(host.cells);inv[40],inv[res.output_slot]=inv[res.output_slot],inv[40];host.cells=tuple(inv);counter+=1;q=RoutineRequest(s.owner,s.world,s.deployment,s.session,U(counter),clock,7,'repair',part_digest('stormfern_wrap',1),partv.receipt,1,False)
       rr,_=routine.preview(host,q);rp=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.nonce,'TOOL_REPAIR_USE',hs.revision+1,clock,clock+60,routine_intent(routine.source,rr));fh.ledger=routine;routine.prepare(host,q,rp);start(f,rp);routine.start(host,rp);host.cells=rr.inventoryAfter;host.tick=clock+1;doc=routine_fields(routine.source,rr,rp,host.tick);doc['nativeFileSha']=h(f'quote-repair:{clock}'.encode());raw=canonical(doc);host.wire=HarvestWire(raw,digest(routine.repair_key,(ROUTINE_REPAIR+'\0').encode()+raw,'sha256'));v=routine.recover(host,rp);settle(f,v);hj.apply_first_service(s.owner);hs=rp;clock+=1000
      else:raise AssertionError('actual earned Lockbank repair loop did not accumulate reserve')
      stock,_=budget.ledger(s.owner);self.assertGreaterEqual(sum(stock.get(('stormfern_fiber',g),0) for g in (1,2,3)),2);self.assertEqual(stock.get(('stormfern_wrap',1),0),2)
      db=DiscoveryBook(Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes());dj=DiscoveryJournal(Path(tmp)/'lockbank-discovery',db,s.world,s.deployment,mj.scope[2],b'T'*32,create=True)
      obs=Observation(s.owner,s.session,s.world,s.deployment,boot,s.stage,s.geometry,s.packset,mj.scope[2],db.identity,'a'*64,'b'*64,3,clock,999,(float(1534.5).hex(),float(69.1).hex(),float(672.5).hex()));raw=canonical(obs.fields());discovery=dj.ingest(raw,digest(b'T'*32,(DISCOVERY_DOMAIN+'\0').encode()+raw,'sha256'),boot,clock)
      issuer=PickIssuer(Path(tmp)/'lockbank-issuer',dj,budget,b'V'*32,create=True);budget.attach_lockbank_issuer(issuer);quotes=QuoteJournal(Path(tmp)/'lockbank-quotes',issuer,b'Y'*32,b'X'*32,create=True)
      q=PickRequest(s.owner,s.world,s.deployment,s.session,U(20000),U(20001),clock+1,7,'a'*64,'b'*64,discovery,'c'*64,3)
      env=dict(schema=NATIVE_QUOTE,scope=dict(stage=s.stage,geometry=s.geometry,packset=s.packset,world=s.world,deployment=s.deployment,runtime=mj.scope[2]),boot=boot,observed=clock+1,request=asdict(q),cells=[asdict(c) if c else None for c in host.cells]);raw=canonical(env);ack,tag=quotes.ingest_quote(raw,digest(b'Y'*32,(NATIVE_QUOTE+'\0').encode()+raw,'sha256'),boot,clock+1)
      d=json.loads(ack);quote=quotes._quote(canonical(d['quote']));self.assertTrue(quote.higher);c=Confirm(s.owner,s.session,quote.sha(),clock+2,True,grades(quote));env=dict(schema=NATIVE_CONFIRM,scope=env['scope'],boot=boot,observed=clock+2,confirm=asdict(c),cells=env['cells']);raw=canonical(env);(_,tag),after=quotes.ingest_confirm(raw,digest(b'Y'*32,(NATIVE_CONFIRM+'\0').encode()+raw,'sha256'),boot,clock+2)
      self.assertEqual(sum(x.count for x in after if x and x.key=='stormfern_wrap'),1);self.assertEqual(quotes.db.execute("SELECT phase FROM quotes").fetchone()[0],'CONFIRMED')
      # Confirmation is not a tool payment, so independently earned stock
      # still unchanged until actual native same-file shared release.
      self.assertEqual(budget.ledger(s.owner)[0],stock)
      from corrected_lockbank_grade_issuer import Journal as GradeIssuer,intent as grade_intent,fields as grade_fields,WIRE as GRADE_WIRE
      class IssuerHost:
       def exact_grade_issuer_inventory(self,*a):return host.cells
       def exact_grade_issuer_gate(self,*a):return True
       def exact_grade_issuer_frozen(self,*a):return True
       def exact_grade_issuer_saved_tick(self,*a):return self.saved
       def exact_grade_issuer_saved_wire(self,*a):return self.wire
       def exact_grade_issuer_same_file(self,*a):return True
      gi=GradeIssuer(Path(tmp)/'lockbank-grade-issuer',quotes,b'W'*32,create=True);budget.attach_lockbank_grade_issuer(gi);ih=IssuerHost()
      worker_mode=os.getenv('ORIGINS_LOCKBANK_RUNTIME_WORKER');worker=None;marker_candidate=os.getenv('ORIGINS_LOCKBANK_OFFLINE_CANDIDATE')
      if marker_candidate:
       from corrected_lockbank_marker_journal import Journal as MarkerJournal,Seat as MarkerSeat,OFFLINE_REVIEW
       from corrected_lockbank_practical import Journal as Practical,Hit as PracticalHit,event as practical_event,DOMAIN as PRACTICAL_DOMAIN
       directory=Path(marker_candidate);mr=(directory/'candidate.json').read_bytes();md=json.loads(mr);sd=dict(md['seat']);sd.pop('schema');sd.pop('legacy');marker_seat=MarkerSeat(**sd);mt=bytes.fromhex(md['tag'])
       marker_journal=MarkerJournal(Path(tmp)/'lockbank-marker',db.lockbank,s.world,s.deployment,mj.scope[2],b'm'*32,b'J'*32 if worker_mode else b'n'*32,create=True,offline_review_key=b'D'*32)
       marker_proof=marker_journal.import_reviewed_offline(marker_seat,mt,mr,digest(b'D'*32,(OFFLINE_REVIEW+'\0').encode()+mr,'sha256'),directory,[U(n) for n in range(10,54)],stopped=True)
       practical=Practical(Path(tmp)/'lockbank-practical',gi,marker_journal,marker_seat,mt,b'F'*32,create=True)
       if worker_mode:
        from corrected_lockbank_paid import Journal as ClayJournal
        from corrected_lockbank_runtime_adapter import Adapter
        from corrected_profession_worker import StarterAdapters,Worker,LiveOwnerEvidence,LIVE,ACK,sign,auth,plan_doc
        clay=ClayJournal(Path(tmp)/'lockbank-clay',db.lockbank,f,marker_journal,marker_seat,b'H'*32,b'N'*32,create=True)
        budget.l=clay;live=LiveOwnerEvidence(dict(stage=s.stage,geometry=s.geometry,packset=s.packset,world=s.world,deployment=s.deployment),boot,b'R'*32);f.host=live
        adapters=StarterAdapters(ij,hj,kit=j,recurring=routine,lockbank_lane=Adapter(gi,practical,clay));live.bind(adapters);worker=Worker(Path(tmp)/'lockbank-worker',adapters,f,b'R'*32,b'A'*32,explicit=True,create=True,live_evidence=live)
        def send(phase,nonce,now,request=None,plan=None,proof=None,proofTag=None):
         observed=json.loads(bytes.fromhex(proof))['tick'] if phase=='SAVED' else now
         ra,tag=sign(LIVE,dict(scope=worker.scope,phase=phase,owner=s.owner,nonce=nonce,request=request,plan=plan,proof=proof,proofTag=proofTag,boot=boot,observed=observed),b'R'*32);ack,mac=worker.ingest(ra,tag,now);return auth(ack,mac,b'A'*32,ACK)
        def dispatch(res,t):
         self.assertEqual(res['phase'],'RESERVED');p=plan_doc(res['plan']);self.assertEqual(send('RESERVED_FROZEN',p.nonce,t+1,plan=p.body())['phase'],'STARTED');a=send('STARTED_FROZEN',p.nonce,t+2,plan=p.body());self.assertEqual(a['phase'],'DISPATCH');return p,a['payload']
        r=dict(kind='LOCKBANK_GRADE_ISSUE',source=gi.source,request=dict(owner=s.owner,world=s.world,deployment=s.deployment,session=s.session,nonce=q.nonce,tick=clock+2,quoteSha=quote.sha()),cells=[asdict(c) if c else None for c in host.cells],gate='AUTHENTICATED_NATIVE_CONFIRMED_LOCKBANK_COURT')
        plan,payload=dispatch(send('REQUEST',q.nonce,clock+2,request=r),clock+2);order=gi.row(plan)[1];host.cells=order.after;ih.saved=payload['due'];doc=payload['marker']
      if worker is None:
       order=gi.preview(ih,s.owner,quote.sha(),clock+2);plan=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.nonce,'TOOL_ISSUE',hs.revision+1,clock+2,clock+60,grade_intent(gi.source,order));gi.prepare(ih,s.owner,quote.sha(),plan);fh.ledger=gi;start(f,plan);gi.start(ih,plan);host.cells=order.after;ih.saved=clock+3;doc=grade_fields(gi.source,order,plan,ih.saved)
      fixture=os.getenv('ORIGINS_LOCKBANK_GRADE_PAID_CASE')
      if fixture:Path(fixture).write_bytes(canonical(dict(fields=doc,starterSerial=issue.request.serial,before=[asdict(c) if c else None for c in order.before],after=[asdict(c) if c else None for c in order.after])))
      golden=os.getenv('ORIGINS_LOCKBANK_GRADE_PAID_GOLDEN')
      if golden:
       raw,tag=map(bytes.fromhex,next(l.split('CORRECTED_LOCKBANK_GRADE_ISSUER_GOLDEN ',1)[1].strip() for l in Path(golden).read_text().splitlines() if 'CORRECTED_LOCKBANK_GRADE_ISSUER_GOLDEN ' in l).split(':'));saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(canonical(doc),canonical(saved))
      else:doc['nativeFileSha']=h(b'detached paid grade issuer');raw=canonical(doc);tag=digest(b'W'*32,(GRADE_WIRE+'\0').encode()+raw,'sha256')
      if worker is not None:
       self.assertEqual(send('SAVED',plan.nonce,ih.saved+1,plan=plan.body(),proof=raw.hex(),proofTag=tag.hex())['phase'],'SETTLED');paid_issuer=gi.durable(plan)
      else:ih.wire=(raw,tag);paid_issuer=gi.recover(ih,plan);settle(f,paid_issuer)
      self.assertEqual(gi.released(s.owner)[0][2],paid_issuer);post,_=budget.ledger(s.owner);self.assertEqual(sum(post.get(('stormfern_wrap',g),0) for g in (1,2,3)),1)
      self.assertEqual(sum(post.get(('stormfern_fiber',g),0) for g in (1,2,3)),sum(stock.get(('stormfern_fiber',g),0) for g in (1,2,3))-2)
      if marker_candidate:
       from corrected_lockbank_paid import tool_text
       from stage33_cook_paid import fingerprint
       tool=fingerprint(tool_text(s.owner,q.serial,12));selected=order.quote.slot;self.assertLess(selected,9);self.assertEqual(host.cells[selected].digest,tool);events=[]
       # Genuine paid higher-grade pick, no supervised award or wear debit.
       for i,tick in enumerate((clock+100,clock+108,clock+122)):
        hit=PracticalHit(s.owner,s.session,s.world,s.deployment,boot,s.stage,s.geometry,s.packset,mj.scope[2],practical.source,marker_seat.marker,marker_proof,q.serial,paid_issuer.receipt,discovery,U(999),tick,1000+i,selected,tool);hit=replace(hit,event=practical_event(hit));raw=canonical(hit.fields());events.append(hit.fields())
        golden=os.getenv('ORIGINS_LOCKBANK_PRACTICAL_GOLDEN')
        if golden:
         lines=[l.split('CORRECTED_LOCKBANK_PRACTICAL_GOLDEN ',1)[1].strip() for l in Path(golden).read_text().splitlines() if 'CORRECTED_LOCKBANK_PRACTICAL_GOLDEN ' in l];native_raw,seal=map(bytes.fromhex,lines[i].split(':'));self.assertEqual(native_raw,raw)
        else:seal=digest(b'F'*32,(PRACTICAL_DOMAIN+'\0').encode()+raw,'sha256')
        result=practical.ingest(raw,seal,boot,tick);self.assertEqual(result is not None,i==2)
       head=practical.enrollment_head(s.owner);self.assertEqual(head.uses,12);self.assertEqual(head.xp,0);self.assertEqual(head.issuer,paid_issuer.receipt);self.assertEqual(head.discovery,discovery)
       out=os.getenv('ORIGINS_LOCKBANK_PRACTICAL_CASE')
       if out:Path(out).write_bytes(canonical(events))
       if os.getenv('ORIGINS_LOCKBANK_ACTUAL_HARVEST'):
        from corrected_lockbank_paid import Journal as ClayJournal,Hit as ClayHit,Wire as ClayWire,HIT as CLAY_HIT,WIRE as CLAY_WIRE,event_id as clay_event,fields as clay_fields,Order as ClayOrder
        if worker is None:clay=ClayJournal(Path(tmp)/'lockbank-clay',db.lockbank,f,marker_journal,marker_seat,b'H'*32,b'N'*32,create=True)
        class ClayHost:
         def exact_current_corrected_paid_pick_and_practical(self,owner):return practical.enrollment_head(owner)
         def exact_current_corrected_pick_issuer_and_discovery(self,q,*a):return q==head
         def actual_current_corrected_lockbank_hit(self,q):return True
         def native_corrected_lockbank_inventory(self,*a):return host.cells
         def exact_corrected_lockbank_frozen(self,*a):return True
         def native_corrected_lockbank_saved_tick(self,*a):return self.tick
         def native_corrected_lockbank_wire(self,*a):return self.wire
         def exact_corrected_lockbank_same_file_frozen(self,*a):return True
        ch=ClayHost();fh.ledger=clay;budget.l=clay
        if worker is None:clay.enroll(ch,s.owner);self.assertEqual(clay.current(s.owner),head)
        for i,tick in enumerate((clock+300,clock+309,clock+318)):
         hit=ClayHit(s.stage,s.geometry,s.packset,db.lockbank.identity,marker_proof,s.owner,s.world,s.deployment,s.session,marker_seat.marker,q.serial,U(999),tick,0,3,selected,12,tool,head.issuer,head.discovery,head.practical);hit=replace(hit,event=clay_event(hit));raw=canonical(hit.fields());w=ClayWire(raw,digest(b'H'*32,(CLAY_HIT+'\0').encode()+raw,'sha256'))
         if worker is not None:
          r=dict(kind='LOCKBANK_HIT',source=clay.book.identity,request=asdict(hit),cells=[asdict(c) if c else None for c in host.cells],gate='AUTHENTICATED_NATIVE_PAID_LOCKBANK_DIRECT_STRIKE',observation=raw.hex(),observationTag=w.tag.hex());ack=send('REQUEST',hit.event,tick,request=r)
          if i<2:self.assertEqual(ack['phase'],'OBSERVED')
          else:cp,payload=dispatch(ack,tick);order=clay.row(cp)[1]
         elif i<2:clay.observe(ch,hit,w)
         else:
          order=clay.preview(ch,hit,w);self.assertIsInstance(order,ClayOrder);cp=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,hit.event,'HARVEST',plan.revision+1,tick,tick+60,h(canonical(asdict(order))));clay.observe(ch,hit,w,cp)
        if worker is not None:host.cells=order.afterCells;ch.tick=payload['due'];doc=payload['marker']
        else:start(f,cp);clay.start(ch,cp);host.cells=order.afterCells;ch.tick=tick+1;doc=clay_fields(order,cp,ch.tick)
        out=os.getenv('ORIGINS_LOCKBANK_ACTUAL_HARVEST_CASE')
        if out:Path(out).write_bytes(canonical([dict(fields=doc,starterSerial=issue.request.serial,before=[asdict(c) if c else None for c in order.beforeCells],after=[asdict(c) if c else None for c in order.afterCells])]))
        golden=os.getenv('ORIGINS_LOCKBANK_ACTUAL_HARVEST_GOLDEN')
        if golden:
         row=next(json.loads(l.split('CORRECTED_LOCKBANK_PAID_GOLDEN ',1)[1]) for l in Path(golden).read_text().splitlines() if 'CORRECTED_LOCKBANK_PAID_GOLDEN ' in l);raw=row['raw'].encode();saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(canonical(doc),canonical(saved));seal=bytes.fromhex(row['tag'])
        else:doc['nativeFileSha']=h(b'fixture clay native saved file');raw=canonical(doc);seal=digest(b'N'*32,(CLAY_WIRE+'\0').encode()+raw,'sha256')
        if worker is not None:self.assertEqual(send('SAVED',cp.nonce,ch.tick+1,plan=cp.body(),proof=raw.hex(),proofTag=seal.hex())['phase'],'SETTLED');worker.close();f.host=fh
        else:ch.wire=ClayWire(raw,seal);settled=clay.recover(ch,cp);settle(f,settled);clay.release(cp)
        self.assertEqual(clay.current(s.owner).uses,9);self.assertEqual(clay.xp(s.owner),6);self.assertEqual(order.grade,3)
        # Actual separate paid clay source is not misread as starter material.
        self.assertEqual(budget.ledger(s.owner)[0],post);clay.close();budget.l=None
       practical.close();marker_journal.close()
      gi.close();quotes.close();issuer.close();dj.close();budget.lockbank_grade_issuer=None;budget.lockbank_issuer=None
     j.close();wj.close();hj.close();mj.close()
    finally:ij.close();f.close()
if __name__=='__main__':unittest.main()
