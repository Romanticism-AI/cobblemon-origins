"""Independent V2 native transport and actual SQLite graded source: detached."""
from corrected_profession_worker import *
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,WOODLAND
from corrected_starter_acquisition import Book as IssueBook
from corrected_starter_harvest_source import Book as HarvestBook
from corrected_starter_harvest import event_id,hit_fields
from corrected_workshop_paid import Book as WorkshopBook,Journal as WorkshopJournal,DOMAIN as WORKSHOP_DOMAIN
from corrected_recurring_tool_repair import Journal as Routine
from corrected_starter_parts import Journal as Parts
from corrected_workshop_transport import Lane as WorkshopLane
from test_corrected_resource_markers import fixture_journal
from test_corrected_starter_acquisition import U
from tempfile import TemporaryDirectory
from dataclasses import replace
import unittest
class Test(unittest.TestCase):
 def test_two_realms_earned_paid_workshop(self):
  data=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes()
  ib=IssueBook(WOODLAND,data,providers);hb=HarvestBook(WOODLAND,data,providers)
  keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};owner,world,deploy,session,serial=map(U,(3,1,2,4,5));boot=U(777)
  scope=dict(stage=ib.sources.stage,geometry=ib.sources.geometry,packset=ib.sources.packset,world=world,deployment=deploy)
  for realm,recipe,material in ((2,'stormfern_wrap','stormfern_fiber'),(3,'blackglass_rivet','blackglass_copper')):
   with self.subTest(realm=realm),TemporaryDirectory() as tmp:
    d=Path(tmp);fh=LiveOwnerEvidence(scope,boot,b'R'*32);f=CorrectedOwnerFenceJournal(d/'f',world,deploy,scope['stage'],scope['geometry'],scope['packset'],keys,b'v'*32,fh)
    ij=IssueJournal(d/'i',ib,f,b'i'*32,create=True);site=next(v for v in hb.sites.values() if v.realm==realm);mj,marker,proof=fixture_journal(d/'marker',WOODLAND,'STARTER',site.key);hj=HarvestJournal(d/'h',hb,ij,f,b'h'*32,b'n'*32,marker_journal=mj,create=True)
    wb=WorkshopBook(WOODLAND,data,providers,(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes());wj=WorkshopJournal(d/'workshop',wb,f,b'w'*32,create=True);kit=Parts(d/'parts',hj,wj,b'k'*32,service_keys=(b'p'*32,b'q'*32),create=True);routine=Routine(kit,b'K'*32,b'L'*32);lane=WorkshopLane(wj)
    aa=StarterAdapters(ij,hj,kit=kit,recurring=routine,workshop_lane=lane);fh.bind(aa);ww=Worker(d/'w',aa,f,b'R'*32,b'A'*32,explicit=True,create=True,live_evidence=fh)
    def send(phase,nonce,now,request=None,plan=None,proof=None,proofTag=None):
     observed=json.loads(bytes.fromhex(proof))['tick'] if phase=='SAVED' else now
     ra,tag=sign(LIVE,dict(scope=ww.scope,phase=phase,owner=owner,nonce=nonce,request=request,plan=plan,proof=proof,proofTag=proofTag,boot=boot,observed=observed),b'R'*32);ack,mac=ww.ingest(ra,tag,now);return auth(ack,mac,b'A'*32,ACK)
    def settle(a,t,key,domain):
     self.assertEqual(a['phase'],'RESERVED');p=plan_doc(a['plan']);a=send('RESERVED_FROZEN',p.nonce,t+1,plan=p.body());a=send('STARTED_FROZEN',p.nonce,t+2,plan=p.body());self.assertEqual(a['phase'],'DISPATCH')
     doc=a['payload']['marker'];due=a['payload']['due'];fixture=os.getenv('ORIGINS_CORRECTED_WORKSHOP_CISTERN_GOLDEN' if doc.get('recipe')=='cistern_fitting' else 'ORIGINS_CORRECTED_WORKSHOP_TRANSPORT_GOLDEN')
     if domain==WORKSHOP_DOMAIN and fixture:
      rows=[json.loads(line.split('CORRECTED_WORKSHOP_TRANSPORT_GOLDEN ',1)[1]) for line in Path(fixture).read_text().splitlines() if 'CORRECTED_WORKSHOP_TRANSPORT_GOLDEN ' in line]
      native=next(v for v in rows if v['realm']==realm and json.loads(v['raw'])['recipe']==doc['recipe']);raw=native['raw'].encode();tag=bytes.fromhex(native['tag']);saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(saved,doc)
     else:
      doc['nativeFileSha']=h(canonical(doc)+b'detached actual source fixture');raw=canonical(doc);tag=digest(key,domain+raw,'sha256')
     with self.assertRaises(ValueError):send('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag='0'*64)
     self.assertEqual(send('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=tag.hex())['phase'],'SETTLED')
     return p,a['payload']
    try:
     q=Issue(owner,world,deploy,session,U(10),realm,2,serial,100,0,'e'*64,'f'*64);r=dict(kind='TOOL_ISSUE',source=ib.identity,request=asdict(q),cells=[None]*41,gate='AUTHENTICATED_NATIVE_CLASS_COURT',noHistoricalTool=True)
     p,_=settle(send('REQUEST',q.nonce,100,request=r),100,ij.key,b'origins/corrected-starter-acquisition/1/native\0');_,issued=ij.row(p);inv=issued.after
     def request(nonce,t,c,grade=1,phase='PAID'):
      g=dict(phase=phase,originReceipt='d'*64,stationSha='c'*64,realm='zapdos' if realm==2 else 'moltres',issuedTool=True,wear=hj.custody(owner).uses,authenticated=True,oldWritersOff=True)
      snap=dict(owner=owner,world=world,session=session,revision=0,last_nonce=None,selected=0,cells=[asdict(i) if i else None for i in c],progress=dict(rank=[0]*3,practice=[0]*9,xp=[0]*3,first_paid=[]))
      return dict(kind='WORKSHOP',source=wb.identity,request=dict(nonce=nonce,owner=owner,world=world,session=session,tick=t,recipe=recipe,grade=grade),snapshot=snap,gate=g,fresh=True)
     from final_gather_node_coordinator import commodity
     fake=list(inv);fake[1]=Cell(commodity(material,1),4,material,1)
     with self.assertRaises(ValueError):send('REQUEST',U(20),200,request=request(U(20),200,fake))
     # Actual three paid grade-one harvests; reserve leaves one Copper in
     # Moltres. No fake native material source is used for the success.
     for round in range(3):
      head=hj.custody(owner);base=1000+1000*round
      for t in (base,base+6,base+12):
       q=Hit(owner,world,deploy,session,U(99),site.key,marker.marker,proof,serial,head.issueSha,head.toolSha,0,head.uses,t,0);q=replace(q,event=event_id(hb,q));raw=canonical(hit_fields(hb,q));tag=digest(hj.hit_key,(HIT+'\0').encode()+raw,'sha256');r=dict(kind='STARTER_HIT',source=hb.identity,request=asdict(q),cells=[asdict(c) if c else None for c in inv],gate='AUTHENTICATED_NATIVE_DIRECT_STRIKE',observation=raw.hex(),observationTag=tag.hex());a=send('REQUEST',q.event,t,request=r)
       if t<base+12:self.assertEqual(a['phase'],'OBSERVED')
      p,_=settle(a,t,hj.native_key,(WIRE+'\0').encode());_,last=hj.row(p);inv=last.inventoryAfter
     self.assertEqual(routine.material_budget.available(owner,material,1),3)
     with self.assertRaises(ValueError):send('REQUEST',U(21),4200,request=request(U(21),4200,inv,phase='FIELD'))
     with self.assertRaises(ValueError):send('REQUEST',U(22),4200,request=request(U(22),4200,inv,grade=2))
     p,payload=settle(send('REQUEST',U(23),4300,request=request(U(23),4300,inv)),4300,wj._key,WORKSHOP_DOMAIN)
     self.assertEqual(routine.material_budget.available(owner,material,1),1);self.assertEqual(routine.material_budget.available(owner,recipe,1),1)
     self.assertEqual(wj.levels(owner)[0],(16,0,0) if realm==2 else (0,16,0))
     # Actual paid source only: one Fiber + one Wrap cannot finance a
     # Prospector Pick even when native-looking grade stacks are fabricated.
     if realm==2 and os.getenv('ORIGINS_LOCKBANK_QUOTE_NEGATIVE'):
      from corrected_lockbank_discovery import Book as DiscoveryBook,Journal as DiscoveryJournal,Observation,DOMAIN as DISCOVERY_DOMAIN
      from corrected_lockbank_issuer import Journal as PickIssuer,Request as PickRequest,material_unit
      from corrected_lockbank_grade_choice import QuoteJournal,NATIVE_QUOTE
      db=DiscoveryBook(data,providers);dj=DiscoveryJournal(d/'lockbank-discovery',db,world,deploy,'a'*64,b'T'*32,create=True)
      observation=Observation(owner,session,world,deploy,boot,scope['stage'],scope['geometry'],scope['packset'],'a'*64,db.identity,'a'*64,'b'*64,3,4500,999,(float(1534.5).hex(),float(69.1).hex(),float(672.5).hex()));raw=canonical(observation.fields());survey=dj.ingest(raw,digest(b'T'*32,(DISCOVERY_DOMAIN+'\0').encode()+raw,'sha256'),boot,4500)
      issuer=PickIssuer(d/'lockbank-issuer',dj,routine.material_budget,b'V'*32,create=True);routine.material_budget.attach_lockbank_issuer(issuer)
      quotes=QuoteJournal(d/'lockbank-quotes',issuer,b'Y'*32,b'X'*32,create=True)
      q=PickRequest(owner,world,deploy,session,U(500),U(501),4600,0,'a'*64,'b'*64,survey,'c'*64,3)
      forged=[None]*41;forged[1]=Cell(material_unit('stormfern_fiber',1),2,'stormfern_fiber',1);forged[2]=Cell(material_unit('stormfern_wrap',1),2,'stormfern_wrap',1);forged[3]=Cell(material_unit('stormfern_fiber',3),8,'stormfern_fiber',3);forged[4]=Cell(material_unit('stormfern_wrap',3),8,'stormfern_wrap',3)
      raw=canonical(dict(schema=NATIVE_QUOTE,scope=dict(scope,runtime='a'*64),boot=boot,observed=4600,request=asdict(q),cells=[asdict(c) if c else None for c in forged]))
      with self.assertRaises(ValueError):quotes.ingest_quote(raw,digest(b'Y'*32,(NATIVE_QUOTE+'\0').encode()+raw,'sha256'),boot,4600)
      self.assertEqual(quotes.db.execute('SELECT count(*) FROM quotes').fetchone()[0],0)
      self.assertEqual(routine.material_budget.available(owner,'stormfern_fiber',1),1);self.assertEqual(routine.material_budget.available(owner,'stormfern_wrap',1),1)
      quotes.close();issuer.close();dj.close();routine.material_budget.lockbank_issuer=None
     out=os.getenv('ORIGINS_CORRECTED_WORKSHOP_TRANSPORT_'+str(realm))
     if out:Path(out).write_bytes(canonical(payload))
     if realm==3:
      # The last independently earned Copper and actual paid Rivet close
      # this chain into a native Cistern Fitting, without stock mint.
      current=wj.current(owner);_,wo=lane.row(p);before=wo.projection.after
      req=request(U(24),4400,[None if c is None else Cell(c.native_unit_sha,c.count,c.key,c.grade) for c in before.cells])
      req['request']['recipe']='cistern_fitting';req['fresh']=False
      req['snapshot']['revision']=current[0];req['snapshot']['last_nonce']=current[1];req['snapshot']['progress']=asdict(current[2])
      p2,pay2=settle(send('REQUEST',U(24),4400,request=req),4400,wj._key,WORKSHOP_DOMAIN)
      self.assertEqual(routine.material_budget.available(owner,material,1),0);self.assertEqual(routine.material_budget.available(owner,recipe,1),0);self.assertEqual(routine.material_budget.available(owner,'cistern_fitting',1),1)
      out2=os.getenv('ORIGINS_CORRECTED_WORKSHOP_TRANSPORT_CISTERN')
      if out2:Path(out2).write_bytes(canonical(dict(pay2,prior=payload['marker'])))

    finally:ww.close();kit.close();wj.close();hj.close();ij.close();mj.close();f.close()
if __name__=='__main__':unittest.main()
