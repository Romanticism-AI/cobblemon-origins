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
import unittest
class Host(HarvestHost):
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
     j.close();j=Journal(Path(tmp)/'part',hj,wj,b'a'*32,service_keys=(custody,paid));self.assertEqual(j.settle_starter_service(p,cr,ct,sr,st,custody,paid),e);self.assertTrue(j.durable_starter_service(p,p.intent));j.close();wj.close();hj.close();mj.close()
    finally:ij.close();f.close()
if __name__=='__main__':unittest.main()
