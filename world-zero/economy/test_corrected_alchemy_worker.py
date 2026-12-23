"""Actual paid source journals and native-signed worker phases, detached only."""
from corrected_profession_worker import *
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,WOODLAND
from corrected_starter_acquisition import Book as IssueBook
from corrected_starter_harvest_source import Book as HarvestBook
from corrected_starter_harvest import event_id,hit_fields
from corrected_food_source import Book as FoodBook
from corrected_profession_sources import CorrectedSources
from corrected_workshop_paid import Book as WorkshopBook,Journal as WorkshopJournal
from corrected_recurring_tool_repair import Journal as Routine
from corrected_starter_parts import Journal as Parts
from stage33_alchemy_paid import Request,Gate,Progress,Snapshot,project
from test_corrected_resource_markers import fixture_journal
from test_corrected_food_nodes import hit,next_hit
from test_corrected_starter_acquisition import FH,U
from tempfile import TemporaryDirectory
import unittest
from dataclasses import replace
class Test(unittest.TestCase):
 def test_earned_same_grade_raw_binder_paid_salve_and_cook_share(self):
  data=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes()
  ib=IssueBook(WOODLAND,data,providers);hb=HarvestBook(WOODLAND,data,providers);fb=FoodBook(WOODLAND,data,providers);cb=CorrectedSources(WOODLAND,data,providers)
  keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};fh=FH();owner,world,deploy,session,serial=map(U,(3,1,2,4,5))
  with TemporaryDirectory() as tmp:
   d=Path(tmp);f=CorrectedOwnerFenceJournal(d/'f',world,deploy,ib.sources.stage,ib.sources.geometry,ib.sources.packset,keys,b'v'*32,fh)
   ij=IssueJournal(d/'i',ib,f,b'i'*32,create=True);site=next(v for v in hb.sites.values() if v.realm==1);smj,starter_marker,starter_proof=fixture_journal(d/'starter',hb.sources.stage,'STARTER',site.key);hj=HarvestJournal(d/'h',hb,ij,f,b'h'*32,b'n'*32,marker_journal=smj,create=True)
   wb=WorkshopBook(WOODLAND,data,providers,(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes());wj=WorkshopJournal(d/'workshop',wb,f,b'w'*32,create=True);kit=Parts(d/'parts',hj,wj,b'k'*32,service_keys=(b'p'*32,b'q'*32),create=True)
   foodsite=fb.sites['pith_west'];mj,marker,proof=fixture_journal(d/'marker',WOODLAND,'FOOD',foodsite.key)
   fj=edible.Journal(d/'food',fb,f,b'F'*32,b'G'*32,marker_journal=mj,create=True);cj=cook.CorrectedCookJournal(d/'cook',cb,f,b'C'*32,food=fj,create=True);aj=alchemy.CorrectedAlchemyJournal(d/'alchemy',cb,f,b'J'*32,create=True);routine=Routine(kit,b'K'*32,b'L'*32,alchemy=aj);aj.attach_edible_credit(cj);sb=salve.Book(WOODLAND,data,providers);sj=salve.Journal(d/'salve',sb,f,b'S'*32,aj,create=True)
   aa=StarterAdapters(ij,hj,kit=kit,recurring=routine,food=fj,cook_journal=cj,alchemy_journal=aj,salve_journal=sj);fh.ledger=aa;ww=Worker(d/'w',aa,f,b'R'*32,b'A'*32,explicit=True,create=True)
   def frame(phase,nonce,now,request=None,plan=None,proof=None,proofTag=None):
    raw,tag=sign(TRANSPORT,dict(scope=ww.scope,phase=phase,owner=owner,nonce=nonce,request=request,plan=plan,proof=proof,proofTag=proofTag),b'R'*32);ack,mac=ww.ingest(raw,tag,now)
    self.assertEqual(ww.ingest(raw,tag,now),(ack,mac));return auth(ack,mac,b'A'*32,ACK)
   native_cases=[];salve_cases=[]
   def settle(a,tick,key,domain):
    self.assertEqual(a['phase'],'RESERVED');p=plan_doc(a['plan']);a=frame('RESERVED_FROZEN',p.nonce,tick+1,plan=p.body());self.assertEqual(a['phase'],'STARTED')
    a=frame('STARTED_FROZEN',p.nonce,tick+2,plan=p.body());self.assertEqual(a['phase'],'DISPATCH');doc=a['payload']['marker'];due=a['payload']['due']
    if p.lane=='ALCHEMY':
     _,order=aj.row(p);native_cases.append(dict(fields=doc.copy(),before=asdict(order.before),after=asdict(order.after)))
     golden=os.getenv('ORIGINS_ALCHEMY_ACTUAL_WORKER_GOLDEN')
     if golden:
      rows=[json.loads(l.split('CORRECTED_ALCHEMY_GOLDEN ',1)[1]) for l in Path(golden).read_text().splitlines() if 'CORRECTED_ALCHEMY_GOLDEN ' in l];self.assertEqual(len(rows),1);raw=rows[0]['raw'].encode();saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(canonical(saved),canonical(doc));tag=bytes.fromhex(rows[0]['tag'])
     else:doc['nativeFileSha']=h(canonical(doc)+b'synthetic fixture');raw=canonical(doc);tag=digest(key,domain+raw,'sha256')
    elif p.lane=='ALCHEMY_USE':
     _,order=sj.row(p);salve_cases.append(dict(fields=doc.copy(),before=asdict(order.before),after=asdict(order.after)))
     golden=os.getenv('ORIGINS_SALVE_ACTUAL_WORKER_GOLDEN')
     if golden:
      rows=[json.loads(l.split('CORRECTED_SALVE_USE_GOLDEN ',1)[1]) for l in Path(golden).read_text().splitlines() if 'CORRECTED_SALVE_USE_GOLDEN ' in l];self.assertEqual(len(rows),1);raw=rows[0]['raw'].encode();saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(canonical(saved),canonical(doc));tag=bytes.fromhex(rows[0]['tag'])
     else:doc['nativeFileSha']=h(canonical(doc)+b'synthetic fixture');raw=canonical(doc);tag=digest(key,domain+raw,'sha256')
    else:doc['nativeFileSha']=h(canonical(doc)+b'synthetic fixture');raw=canonical(doc);tag=digest(key,domain+raw,'sha256')
    a=frame('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=tag.hex());self.assertEqual(a['phase'],'SETTLED');return p
   def food_harvest(tick):
    q=hit(fb,foodsite,owner,world,session,marker.marker,U(90),tick,deploy,proof)
    for q in (q,next_hit(q,tick+9)):
     raw=canonical(edible.hit_fields(q));tag=digest(fj.hit_key,edible.HIT_DOMAIN+raw,'sha256')
     req=dict(kind='FOOD_HIT',source=fb.identity,request=asdict(q),cells=[None]*41,selected=0,gate='AUTHENTICATED_NATIVE_EDIBLE_STRIKE',observation=raw.hex(),observationTag=tag.hex())
     a=frame('REQUEST',q.event,q.tick,request=req)
     if q.tick==tick:self.assertEqual(a['phase'],'OBSERVED')
    return settle(a,q.tick,fj.key,edible.DOMAIN)
   try:
    q=Issue(owner,world,deploy,session,U(10),1,2,serial,100,0,'e'*64,'f'*64);r=dict(kind='TOOL_ISSUE',source=ib.identity,request=asdict(q),cells=[None]*41,gate='AUTHENTICATED_NATIVE_CLASS_COURT',noHistoricalTool=True)
    p=settle(frame('REQUEST',q.nonce,100,request=r),100,ij.key,b'origins/corrected-starter-acquisition/1/native\0');hj.enroll(owner);_,issued=ij.row(p);inv=issued.after
    from final_gather_node_coordinator import commodity
    rec=cb.alchemy.recipes[1,1]
    def brew_request(nonce,tick,cells0,**kw):
     req=Request(owner,world,session,nonce,tick,1,1);b=Snapshot(owner,world,session,0,None,0,tuple(cells0),Progress());g=Gate(req,'b'*64,'c'*64,'d'*64,True,True,True);t=project(cb.alchemy,req,b,g);g=replace(g,custody_sha=aj.custody(t));return dict(kind='ALCHEMY',source=cb.identity,request=asdict(req),snapshot=asdict(b),gate=asdict(g),fresh=True)
    def use_request(nonce,tick,due_active,prior,inv0,revision=0,last_nonce=None,fresh=True):
     r=salve.Request(owner,world,session,nonce,tick,tick+20,1,1,'pith_west',due_active-20,due_active,0);g=salve.Gate(r,sj.credit.calculate(owner).evidence_sha,'c'*64,'d'*64,True,True,True);b=salve.Snapshot(owner,world,session,revision,last_nonce,0,tuple(inv0),prior,())
     return dict(kind='ALCHEMY_USE',source=sb.identity,request=asdict(r),snapshot=asdict(b),gate=asdict(g),fresh=fresh)
    fake=list(inv);fake[40]=Cell(rec.output,1,None,None)
    with self.assertRaises(ValueError):frame('REQUEST',U(105),150,request=use_request(U(105),150,200,salve.Progress(),fake))
    forged=list(inv);forged[1]=Cell(rec.raw,3,None,None);forged[2]=Cell(commodity(rec.material,1),1,rec.material,1);forged[3]=Cell(commodity(rec.material,3),2,rec.material,3)
    with self.assertRaises(ValueError):frame('REQUEST',U(101),200,request=brew_request(U(101),200,forged))
    # Three genuine paid timber harvests. First Q1, two Q3 reserved binder units.
    for i,spacing in enumerate((6,9,9)):
     base=1000+i*1000;head=hj.custody(owner)
     for tick in (base,base+spacing,base+2*spacing):
      qh=Hit(owner,world,deploy,session,U(99),site.key,starter_marker.marker,starter_proof,serial,head.issueSha,head.toolSha,0,head.uses,tick,0);qh=replace(qh,event=event_id(hb,qh));raw=canonical(hit_fields(hb,qh));tag=digest(hj.hit_key,(HIT+'\0').encode()+raw,'sha256');req=dict(kind='STARTER_HIT',source=hb.identity,request=asdict(qh),cells=[asdict(c) if c else None for c in inv],gate='AUTHENTICATED_NATIVE_DIRECT_STRIKE',observation=raw.hex(),observationTag=tag.hex());a=frame('REQUEST',qh.event,tick,request=req)
      if tick<base+2*spacing:self.assertEqual(a['phase'],'OBSERVED')
     p=settle(a,tick,hj.native_key,(WIRE+'\0').encode());_,last=hj.row(p);inv=last.inventoryAfter
    self.assertEqual(hj.custody(owner).stock,(1,0,2));self.assertEqual(routine.material_budget.available(owner,'frostpine_timber',1),1)
    # An actual paid binder alone is never authority for unearned raw.
    with self.assertRaises(ValueError):frame('REQUEST',U(102),4000,request=brew_request(U(102),4000,forged))
    for clock in (4100,5100,6100):food_harvest(clock)
    self.assertEqual(cj.available_food(owner).count(1,1),3)
    inv=list(inv);ix=next(i for i,c in enumerate(inv[:36]) if c is None);inv[ix]=Cell(rec.raw,3,None,None)
    from corrected_alchemy_runtime_frame import frame as alframe
    before_frame=alframe(aj,U(777),'a'*64,1,7000,[owner],b'Y'*32)
    brew=brew_request(U(103),7000,inv);p=settle(frame('REQUEST',U(103),7000,request=brew),7000,aj.key,alchemy.DOMAIN)
    self.assertEqual(aj.level(owner),(12,1,(1,0,0)));self.assertEqual(cj.available_food(owner).count(1,1),2);self.assertEqual(routine.material_budget.available(owner,'frostpine_timber',1),0);self.assertEqual(routine.material_budget.available(owner,'frostpine_timber',3),2)
    after_frame=alframe(aj,U(777),'a'*64,2,7010,[owner],b'Y'*32)
    out=os.getenv('ORIGINS_ALCHEMY_RUNTIME_CACHE_FIXTURE')
    if out:Path(out).write_text('\n'.join(raw.hex()+':'+tag.hex() for raw,tag in (before_frame,after_frame)))
    emit=os.getenv('ORIGINS_ALCHEMY_WORKER_NATIVE_CASE')
    if emit:
     Path(emit).write_bytes(canonical(native_cases));Path(emit+'.custody').write_text(brew['gate']['custody_sha'])
    row,order=aj.row(p);self.assertEqual(order.after.cells[order.slot],Cell(rec.output,1,None,None));self.assertEqual(order.after.cells[ix].count,2)
    # Genuine paid output only; native field use schedules a fixed future
    # due tick, consumes exactly the offhand Salve, adds Night Vision, no XP.
    use_inv=list(order.after.cells);use_inv[40]=use_inv[order.slot];use_inv[order.slot]=None
    self.assertEqual(sj.credit.calculate(owner).count(1,1),1)
    from corrected_salve_runtime_frame import frame as svframe
    sv_before=svframe(sj,U(777),'a'*64,1,7020,[owner],b'Z'*32)
    q=use_request(U(106),7020,800,salve.Progress(),use_inv);up=settle(frame('REQUEST',U(106),7020,request=q),7020,sj.key,salve.DOMAIN);rr,used=sj.row(up)
    self.assertEqual(used.duration,360);self.assertIsNone(used.after.cells[40]);self.assertEqual(used.after.effects,(salve.pure.night(360),));self.assertEqual(sj.released(owner).salve_due_active,2000);self.assertEqual(sj.credit.calculate(owner).count(1,1),0)
    sv_after=svframe(sj,U(777),'a'*64,2,7041,[owner],b'Z'*32)
    out=os.getenv('ORIGINS_SALVE_RUNTIME_CACHE_FIXTURE')
    if out:Path(out).write_text('\n'.join(raw.hex()+':'+tag.hex() for raw,tag in (sv_before,sv_after)))
    out=os.getenv('ORIGINS_SALVE_WORKER_NATIVE_CASE')
    if out:Path(out).write_bytes(canonical(salve_cases));Path(out+'.request').write_bytes(canonical(q))
    self.assertEqual(aj.level(owner),(12,1,(1,0,0)))
    # A counterfeit replacement after cooldown still cannot reclaim spent
    # output credit. The previous local native receipt remains intact.
    fake=list(used.after.cells);fake[40]=Cell(rec.output,1,None,None);q=use_request(U(107),7080,2100,used.after.progress,fake,1,used.after.last_nonce,False)
    with self.assertRaises(ValueError):frame('REQUEST',U(107),7080,request=q)
    # Native Cook consumes the exact reserve; a second use of the same ledger
    # cannot credit either profession. Joint history remains valid after restart.
    from stage33_cook_paid import Request as CR,Gate as CG,Snapshot as CS,Progress as CP
    q=CR(owner,world,session,U(104),7100,1,1);g=CG(q,cj.available_food(owner).evidence_sha,'c'*64,'d'*64,True,True,True);s=CS(owner,world,session,0,None,0,used.after.cells,CP());r=dict(kind='COOK',source=cb.identity,request=asdict(q),snapshot=asdict(s),gate=asdict(g),fresh=True)
    cp=settle(frame('REQUEST',q.nonce,q.tick,request=r),q.tick,cj.key,cook.DOMAIN);self.assertEqual(cj.available_food(owner).count(1,1),0);self.assertEqual(aj.level(owner),(12,1,(1,0,0)))
    # A later independently paid binder changes the *current* material digest,
    # never invalidating the exact earlier Alchemy custody prefix.
    _,ct=cj.row(cp);inv=ct.after.cells;head=hj.custody(owner)
    for clock in (8000,8009,8018):
     qh=Hit(owner,world,deploy,session,U(99),site.key,starter_marker.marker,starter_proof,serial,head.issueSha,head.toolSha,0,head.uses,clock,0);qh=replace(qh,event=event_id(hb,qh));raw=canonical(hit_fields(hb,qh));tag=digest(hj.hit_key,(HIT+'\0').encode()+raw,'sha256');req=dict(kind='STARTER_HIT',source=hb.identity,request=asdict(qh),cells=[asdict(c) if c else None for c in inv],gate='AUTHENTICATED_NATIVE_DIRECT_STRIKE',observation=raw.hex(),observationTag=tag.hex());a=frame('REQUEST',qh.event,clock,request=req)
    settle(a,clock,hj.native_key,(WIRE+'\0').encode());self.assertEqual(routine.material_budget.available(owner,'frostpine_timber',3),3);self.assertEqual(cj.available_food(owner).count(1,1),0);self.assertEqual(sj.credit.calculate(owner).count(1,1),0)
    ww.close();ww=Worker(d/'w',aa,f,b'R'*32,b'A'*32,explicit=True);self.assertEqual(cj.available_food(owner).count(1,1),0);self.assertEqual(aj.durable(p).plan,p);self.assertEqual(sj.durable(up).plan,up);self.assertEqual(sj.credit.calculate(owner).count(1,1),0)
   finally:ww.close();sj.close();aj.close();cj.close();fj.close();kit.close();wj.close();hj.close();ij.close();mj.close();smj.close();f.close()
if __name__=='__main__':unittest.main()
