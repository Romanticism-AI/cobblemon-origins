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
    last_harvest={}
    def gather(clock,prior,expected,domain,spacing=9):
     fh.ledger=hj
     for tick in (clock,clock+spacing,clock+2*spacing):
      q=replace(t.hit,tick=tick,event=U(99),uses=hj.custody(s.owner).uses);q=replace(q,event=event_id(book,q));raw=canonical(hit_fields(book,q));w=HarvestWire(raw,digest(b'h'*32,(HIT+'\0').encode()+raw,'sha256'))
      if tick<clock+2*spacing:hj.observe(host,q,w);continue
      post=hj.preview(host,q,w);self.assertIsInstance(post,expected);hs=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.event,'HARVEST',prior.revision+1,tick,tick+60,h(canonical(asdict(post))));hj.observe(host,q,w,hs)
     start(f,hs);hj.start(host,hs);host.cells=post.inventoryAfter;host.tick=clock+2*spacing+1;doc=harvest_fields(book,post,hs,host.tick);doc['nativeFileSha']=h(str(clock).encode());last_harvest.clear();last_harvest.update(doc);raw=canonical(doc);host.wire=HarvestWire(raw,digest(b'z'*32,(domain+'\0').encode()+raw,'sha256'));v=hj.recover(host,hs);settle(f,v);hj.release(hs);return hs
    hs=gather(6000,hs,Continuation,CONTINUATION);hs=gather(7000,hs,Continuation,CONTINUATION)
    self.assertEqual(j.current_wear(s.owner),3);self.assertEqual(hj.custody(s.owner).stock,(0,0,6))
    inv=list(host.cells);spare=next(i for i,c in enumerate(inv[:36]) if i!=7 and c is not None and c.key is None);inv[spare]=None;host.cells=tuple(inv)
    from corrected_profession_worker import Worker,StarterAdapters,LiveOwnerEvidence,LIVE,ACK,sign,auth,plan_doc
    from corrected_recurring_runtime_frame import frame as repair_frame
    aa=StarterAdapters(ij,hj,kit=j,recurring=routine);boot=U(777);live=LiveOwnerEvidence(dict(stage=s.stage,geometry=s.geometry,packset=s.packset,world=s.world,deployment=s.deployment),boot,b'Y'*32);f.host=live;live.bind(aa);ww=Worker(Path(tmp)/'worker',aa,f,b'Y'*32,b'A'*32,explicit=True,create=True,live_evidence=live)
    def worker_frame(phase,nonce,now,request=None,plan=None,proof=None,proofTag=None):
     observed=json.loads(bytes.fromhex(proof))['tick'] if phase=='SAVED' else now;raw,tag=sign(LIVE,dict(scope=ww.scope,phase=phase,owner=s.owner,nonce=nonce,request=request,plan=plan,proof=proof,proofTag=proofTag,boot=boot,observed=observed),b'Y'*32);ar,at=ww.ingest(raw,tag,now);self.assertEqual(ww.ingest(raw,tag,now),(ar,at));return auth(ar,at,b'A'*32,ACK)
    def order(prior,kind,partIssue,clock,nonce):
     q=RoutineRequest(s.owner,s.world,s.deployment,s.session,U(nonce),clock,7,kind,KIT,partIssue,0,False);rr,_=routine.preview(host,q);lane='TOOL_REPAIR_CRAFT' if kind=='craft' else 'TOOL_REPAIR_USE';fh.ledger=aa
     r=dict(kind=lane,source=routine.source,request=asdict(q),cells=[asdict(c) if c else None for c in host.cells],gate='AUTHENTICATED_NATIVE_ROUTINE_COURT');a=worker_frame('REQUEST',q.nonce,clock,request=r);self.assertEqual(a['phase'],'RESERVED');rs=plan_doc(a['plan']);self.assertEqual(rs.revision,prior.revision+1);self.assertEqual(rs.intent,routine_intent(routine.source,rr))
     a=worker_frame('RESERVED_FROZEN',q.nonce,clock+1,plan=rs.body());self.assertEqual(a['phase'],'STARTED');a=worker_frame('STARTED_FROZEN',q.nonce,clock+2,plan=rs.body());self.assertEqual(a['phase'],'DISPATCH');due=a['payload']['due'];doc=a['payload']['marker'];self.assertEqual(canonical(doc),canonical(routine_fields(routine.source,rr,rs,due)))
     fixture=os.getenv('ORIGINS_RECURRING_RUNTIME_NATIVE_FIXTURE_1_'+kind.upper())
     if fixture:Path(fixture).write_bytes(canonical(dict(fields=doc,issue=json.loads(issue_row['raw']),continuation=last_harvest,service=m,before=[asdict(c) if c else None for c in rr.inventoryBefore],after=[asdict(c) if c else None for c in rr.inventoryAfter])))
     golden=os.getenv('ORIGINS_RECURRING_RUNTIME_NATIVE_GOLDEN_1_'+kind.upper())
     if golden:
      row=next(json.loads(line.split('CORRECTED_RECURRING_RUNTIME_GOLDEN ',1)[1]) for line in Path(golden).read_text().splitlines() if 'CORRECTED_RECURRING_RUNTIME_GOLDEN ' in line and json.loads(json.loads(line.split('CORRECTED_RECURRING_RUNTIME_GOLDEN ',1)[1])['raw'])['kind']==kind);raw=row['raw'].encode();tag=bytes.fromhex(row['tag']);saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(saved,doc)
     else:
      doc['nativeFileSha']=h(str(clock).encode());raw=canonical(doc);domain,key=(ROUTINE_CRAFT,b'c'*32) if kind=='craft' else (ROUTINE_REPAIR,b'd'*32);tag=digest(key,(domain+'\0').encode()+raw,'sha256')

     a=worker_frame('SAVED',q.nonce,due+1,plan=rs.body(),proof=raw.hex(),proofTag=tag.hex());self.assertEqual(a['phase'],'SETTLED');host.cells=rr.inventoryAfter;host.tick=due;v=routine.verify(rs,rr,due,Wire(raw,tag));self.assertTrue(routine.durable(rs));return rr,rs,v
    key=b'Z'*32;cache=[]
    def snapshot(seq,tick):
     raw,tag=repair_frame(routine,boot,mj.scope[2],seq,tick,[s.owner],key);cache.append(raw.hex()+':'+tag.hex());return json.loads(raw)[1]['owners'][0]
    before=snapshot(1,8099);self.assertEqual(before['craft'],routine.kit_source_proof(s.owner));self.assertEqual(before['parts'],[])
    rr,rs,rv=order(hs,'craft',before['craft'],8100,9001);self.assertEqual(rr.after,rr.before)
    mid=snapshot(2,8199);self.assertEqual(mid['parts'],[dict(grade=0,partSha=KIT,partIssue=rv.receipt)])
    inv=list(host.cells);inv[40],inv[rr.slot]=inv[rr.slot],None;host.cells=tuple(inv)
    rr,rs,rv=order(rs,'repair',rv.receipt,8200,9002);self.assertEqual(rr.after.uses,12);hj.apply_first_service(s.owner);self.assertEqual(j.current_wear(s.owner),12)
    final=snapshot(3,8300);self.assertEqual(final['parts'],[]);self.assertEqual(final['head']['uses'],12)
    fixture=os.getenv('ORIGINS_RECURRING_RUNTIME_CACHE_FIXTURE_1')
    if fixture:Path(fixture).write_text('\n'.join(cache)+'\n')
    ww.close();f.host=fh;hs=gather(9000,rs,RoutineContinuation,ROUTINE);self.assertEqual(j.current_wear(s.owner),9);self.assertEqual(hj.custody(s.owner).stock,(0,0,7));self.assertEqual(hj.custody(s.owner).xp,42)
    from corrected_starter_material_budget import MaterialBudget
    budget=routine.material_budget;self.assertEqual(budget.available(s.owner,"frostpine_timber",3),3);self.assertEqual(budget.available(s.owner,"frostpine_timber",1),0);self.assertEqual(len(budget.exact_frame(s.owner,"frostpine_timber",0,0,3)),64)
    with self.assertRaises(ValueError):budget.exact_frame(s.owner,"frostpine_timber",1,0,0)
    with self.assertRaises(ValueError):budget.exact_frame(s.owner,"frostpine_timber",0,0,4)
    # Full exact-source synthetic signed crossprofession economic loop. The
    # fixture assumes native authentication and character level6, NOT gameplay.
    import corrected_capture_stock as stock
    from corrected_capture_profession_progress import CaptureProfession
    from test_corrected_capture_stock import Host as StockHost
    from corrected_frostiron_paid import Journal as CommercialJournal,Book as CommercialBook,Seat as CommercialSeat,Wire as CommercialWire,Node as CommercialNode,OBS as COMMERCIAL_OBS,NATIVE as COMMERCIAL_NATIVE,seat_fields,fields as commercial_fields
    from corrected_profession_aggregation import CommercialRanks
    from corrected_lockbank_paid import Journal as LockbankJournal,Book as LockbankBook,MarkerJournal,MarkerSeat
    from corrected_frostiron_brace import Journal as BraceJournal,Request as BraceRequest,DOMAIN as BRACE_DOMAIN,fields as brace_fields,intent as brace_intent
    from iceglass_slot_plan import InventorySlots,Cell as CommercialCell,MATERIAL_DIGESTS
    wood=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes()
    whole=stock.Book(wood,providers,Path(os.environ['ORIGINS_CORRECTED_COBBLEMON']).read_bytes())
    sk={k:bytes([100+i])*32 for i,k in enumerate(('registry','hit','native','debit','ball'))};shost=StockHost();shost.state=stock.Snapshot(s.owner,s.world,'Articuno',6,1,1,0,None,(None,)*41,(0,0,0,0))
    reg=stock.sign(stock.REGISTRY,dict(scope=stock.mode_scope(f),source=whole.identity,units={k:h(k.encode()) for k in stock.ITEMS},modeUnit=stock.MODE_UNIT),sk['registry']);sj=stock.Journal(Path(tmp)/'capture',whole,f,*reg,sk,create=True);shost.ledger=sj;fh.ledger=sj;sj.enroll(shost,s.owner);rank=CaptureProfession(sj)
    copper=next(k for k,x in whole.nodes.items() if x['realm']=='Articuno' and x['resource']==stock.RAW)
    def stock_pay(prior,action,source,nonce,tick):
     so=stock.order(whole,shost.state,nonce,action,source,0,tick,None,sj.units);sp=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,nonce,'CAPTURE_STOCK',prior.revision+1,tick,tick+80,stock.intent(whole,so));sj.prepare(shost,sp,so);start(f,sp);sj.start(shost,sp);r,_=sj._row(sp);saved=tick+40 if action=='blacksmith_refine' else tick+1;shost.wire=stock.sign(stock.NATIVE,dict(sj.fields(sp,so,r,saved),nativeFileSha=h(f'stock:{tick}'.encode())),sk['native']);shost.state=so.after;v=sj.recover(shost,sp);settle(f,v);return sp
    for i in range(20):
     base=11000+i*1250
     for tick in (base,base+6,base+12):
      n=stock.hit_event(whole.geometry,s.owner,s.session,copper,U(9100),tick);raw,tag=stock.sign(stock.HIT,dict(scope=stock.mode_scope(f),source=whole.identity,actor=s.owner,session=s.session,event=n,node=copper,marker=U(9100),tick=tick),sk['hit']);hit=sj.nursery_hit(shost,raw,tag)
     hs=stock_pay(hs,'harvest_raw_copper',hit,n,tick)
    for i in range(8):hs=stock_pay(hs,'blacksmith_refine',h(b'station'),U(9200+i),36000+i*100)
    self.assertEqual((rank.calculate(s.owner).minerXP,rank.calculate(s.owner).smithXP),(100,40))
    # One same-grade paid Q1 Timber for first Brace. Preserve actual known material.
    inv=list(host.cells);spare=next(i for i,c in enumerate(inv[:36]) if i!=7 and c is not None and c.key is None);inv[spare]=None;host.cells=tuple(inv);hs=gather(38000,hs,RoutineContinuation,ROUTINE,spacing=6)
    self.assertEqual(budget.available(s.owner,'frostpine_timber',1),1)
    lb=LockbankBook(s.stage,wood,providers);ls=MarkerSeat(s.world,s.deployment,s.stage,s.geometry,s.packset,'e'*64,lb.identity,U(9300),U(9301),1,100,180);lm=MarkerJournal(Path(tmp)/'lockbank-marker',lb,s.world,s.deployment,'e'*64,b'L'*32,b'M'*32,create=True);lj=LockbankJournal(Path(tmp)/'lockbank',lb,f,lm,ls,b'N'*32,b'O'*32,create=True)
    progress=CommercialRanks(f,hj,lj,wj,capture=rank);self.assertEqual(progress.base(s.owner),(100,40))
    cb=CommercialBook(wood,providers);cj=CommercialJournal(Path(tmp)/'commercial',cb,f,b'P'*32,b'Q'*32,progress=progress,create=True);bj=BraceJournal(cj,routine.material_budget,b'R'*32)
    from corrected_frostiron_qualification import Journal as QualificationJournal,Hit as QualificationHit,HIT as QUALIFICATION_HIT,event as qualification_event,fields as qualification_fields,FACES as QUALIFICATION_FACES
    class QualificationHost:
     def exact_native_qualification_hit(self,*a):return True
    qhost=QualificationHost();qj=QualificationJournal(Path(tmp)/'qualification',cb,f,b'S'*32,create=True);cj.attach_qualification(qj)
    for i,face in enumerate(QUALIFICATION_FACES):
     base=38500+i*50
     for tick in (base,base+6,base+12):
      hit=QualificationHit(s.owner,s.world,s.deployment,s.session,U(999),U(9450+i),h(f'marker:{face}'.encode()),face,tick,0,6,h(b'origin fixture'),h(b'profile fixture'));hit=replace(hit,event=qualification_event(cb,hit));raw=canonical(qualification_fields(cb,hit));wire=CommercialWire(raw,digest(b'S'*32,(QUALIFICATION_HIT+'\0').encode()+raw,'sha256'));res=qj.observe(qhost,hit,wire)
     self.assertTrue(res)
     with self.assertRaises(ValueError):qj.observe(qhost,hit,wire)
    qual=qj.qualifications(s.owner);self.assertEqual(len(set(qual)),3);self.assertFalse(qj.qualifications(U(7777)))
    qj.close();qj=QualificationJournal(Path(tmp)/'qualification',cb,f,b'S'*32);cj.attach_qualification(qj);self.assertEqual(qj.qualifications(s.owner),qual)
    class CommercialHost:
     def exact_commercial_profile_and_native_source(self,*a):return True
     def exact_commercial_slots(self,*a):return self.cells
     def exact_commercial_frozen(self,*a):return True
     def exact_commercial_saved_tick(self,*a):return self.tick
     def exact_commercial_native_wire(self,*a):return self.wire
     def exact_commercial_same_file_frozen(self,*a):return True
    ch=CommercialHost();ch.cells=InventorySlots(s.owner,s.session,s.world,0,0,(None,)*41);serial=U(9400)
    def com(prior,action,clock,nonce,grade=1):
     fh.ledger=cj;xp=progress.commercial_xp(s.owner,cj);q=CommercialSeat(s.owner,s.world,s.deployment,s.session,nonce,serial,clock,action,grade,U(9401) if action=='harvest' else None,0,6,*xp,qual,h(b'qualified test fixture'))
     raw=canonical(seat_fields(cb,q));wire=CommercialWire(raw,digest(b'P'*32,(COMMERCIAL_OBS+'\0').encode()+raw,'sha256'));t=cj.preview(ch,q,wire)
     if type(t)is CommercialNode:cj.observe(ch,q,wire);return prior
     cs=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,nonce,{'issue':'FROSTIRON_TOOL','harvest':'FROSTIRON_HARVEST','smelt':'FROSTIRON_FORGE'}[action],prior.revision+1,clock,clock+60,h(canonical(asdict(t))));cj.observe(ch,q,wire,cs);start(f,cs);cj.start(ch,cs);ch.cells=t.projection.after;ch.tick=clock+1;doc=commercial_fields(cb,t,cs,ch.tick);doc['nativeFileSha']=h(f'commercial:{clock}'.encode());raw=canonical(doc);ch.wire=CommercialWire(raw,digest(b'Q'*32,(COMMERCIAL_NATIVE+'\0').encode()+raw,'sha256'));v=cj.recover(ch,cs);settle(f,v);cj.release(cs);return cs
    hs=com(hs,'issue',39000,U(9410))
    for base in (40000,41000):
     for k in range(3):hs=com(hs,'harvest',base+k*6,U(base+k))
    hs=com(hs,'smelt',42000,U(9420));self.assertEqual(cj.effective_current(s.owner).credits,(0,0,0,1,0,0))
    material_slot=next(i for i,c in enumerate(ch.cells.cells) if c is not None and c.material==3)
    # Same physical material copied between two normalized native inventory projections.
    inv=list(host.cells);blank=next(i for i,c in enumerate(inv[:36]) if c is None);inv[blank]=Cell(MATERIAL_DIGESTS[3],1,'frostiron_ingot',1);spare=next(i for i,c in enumerate(inv[:36]) if i!=7 and c is not None and c.key is None);inv[spare]=None;bcells=tuple(inv)
    class BraceHost:
     def exact_corrected_brace_gate(self,*a):return True
     def exact_corrected_brace_inventory(self,*a):return self.cells
     def exact_corrected_brace_frozen(self,*a):return True
     def exact_corrected_brace_saved_tick(self,*a):return self.tick
     def exact_corrected_brace_native_wire(self,*a):return self.wire
     def exact_corrected_brace_same_file(self,*a):return True
    from corrected_brace_runtime_frame import frame as brace_frame
    pre_brace=brace_frame(bj,U(777),'a'*64,1,43000,[s.owner],b'Y'*32)
    bh=BraceHost();bh.cells=bcells;rq=BraceRequest(s.owner,s.world,s.deployment,s.session,U(9430),43000,7,1);bo=bj.preview(bh,rq);bp=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,rq.nonce,'FROSTIRON_BRACE',hs.revision+1,rq.tick,rq.tick+60,brace_intent(bj.source,bo));bj.prepare(bh,rq,bp);fh.ledger=bj;start(f,bp);bj.start(bh,bp);bh.cells=bo.inventoryAfter;bh.tick=43001;doc=brace_fields(bj.source,bo,bp,bh.tick);emit=os.getenv('ORIGINS_BRACE_ACTUAL_WORKER_CASE')
    if emit:Path(emit).write_bytes(canonical([dict(fields=doc,serial=issue.request.serial,before=[asdict(c) if c else None for c in bo.inventoryBefore],after=[asdict(c) if c else None for c in bo.inventoryAfter])]))
    golden=os.getenv('ORIGINS_BRACE_ACTUAL_WORKER_GOLDEN')
    if golden:
     rows=[json.loads(l.split('CORRECTED_BRACE_GOLDEN ',1)[1]) for l in Path(golden).read_text().splitlines() if 'CORRECTED_BRACE_GOLDEN ' in l];self.assertEqual(len(rows),1);raw=rows[0]['raw'].encode();saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(canonical(saved),canonical(doc));bh.wire=Wire(raw,bytes.fromhex(rows[0]['tag']))
    else:doc['nativeFileSha']=h(b'brace-fixture-file');raw=canonical(doc);bh.wire=Wire(raw,digest(b'R'*32,(BRACE_DOMAIN+'\0').encode()+raw,'sha256'))
    v=bj.recover(bh,bp);settle(f,v)
    post_brace=brace_frame(bj,U(777),'a'*64,2,43010,[s.owner],b'Y'*32)
    out=os.getenv('ORIGINS_BRACE_RUNTIME_CACHE_FIXTURE')
    if out:Path(out).write_text('\n'.join(raw.hex()+':'+tag.hex() for raw,tag in (pre_brace,post_brace)))
    self.assertEqual((bj.prior(s.owner).xp,cj.effective_current(s.owner).credits),(20,(0,)*6));self.assertEqual(budget.available(s.owner,'frostpine_timber',1),0);self.assertEqual(budget.available(s.owner,'frostiron_brace',1),1)
    with self.assertRaises(ValueError):cj.paid_ingot(s.owner,1)
    removed=list(ch.cells.cells);removed[material_slot]=None;ch.cells=replace(ch.cells,cells=tuple(removed));hs=bp
    for k in range(3):hs=com(hs,'harvest',44000+k*6,U(9440+k))
    self.assertEqual(cj.effective_current(s.owner).credits,(1,0,0,0,0,0));self.assertEqual(progress.commercial_xp(s.owner,cj),(127,52));self.assertEqual(bj.prior(s.owner).xp,20)

    if os.getenv('ORIGINS_SIGNATURE_FUNDED_FIXTURE'):
     # Detached exact paid source extension: replace prior normalized inventory
     # after Brace, earn two new Q1 Timber and a second independently paid Ingot.
     host.cells=bh.cells
     for k in range(3):hs=com(hs,'harvest',45200+k*6,U(9455+k))
     hs=com(hs,'smelt',45800,U(9460))
     self.assertEqual(len(cj.paid_ingot(s.owner,1)),64)
     hs=gather(47000,hs,RoutineContinuation,ROUTINE,spacing=6)
     hs=gather(49000,hs,RoutineContinuation,ROUTINE,spacing=6)
     self.assertEqual(budget.available(s.owner,'frostpine_timber',1),2)
     if wj.current(s.owner) is None:
      import workshop_native_cas as wn
      from test_corrected_workshop_paid import Host as WHost
      wj.enroll(WHost(wb,wn.Snapshot(s.owner,s.world,s.session,0,None,0,(None,)*41,wn.Progress((0,)*3,(0,)*9,(0,)*3,()))),s.owner)
     from signature_private_economy_fixture import exercise
     exercise(self,tmp,f,wj,budget,cj,s.owner,s.session,Path(os.environ['ORIGINS_SIGNATURE_FUNDED_FIXTURE']).read_bytes(),50000,funded=True)
    elif os.getenv('ORIGINS_SIGNATURE_ACTUAL_ECONOMY_FIXTURE'):
     from signature_private_economy_fixture import exercise
     exercise(self,tmp,f,wj,budget,cj,s.owner,s.session,Path(os.environ['ORIGINS_SIGNATURE_ACTUAL_ECONOMY_FIXTURE']).read_bytes(),45000)
    cj.close();qj.close();sj.close();lj.close();lm.close()
    j.close();hj.close();mj.close();wj.close()
   finally:ij.close();f.close()
if __name__=='__main__':unittest.main()
