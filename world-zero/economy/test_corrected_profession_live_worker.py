"""Detached exact V2 native wire/auth tests on actual source bytes; no authenticated client."""
from corrected_profession_worker import *
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,DOMAIN as OWNER_DOMAIN,WOODLAND
from corrected_starter_acquisition import Book as IssueBook
from corrected_starter_harvest_source import Book as HarvestBook
from corrected_starter_harvest import *
from test_corrected_resource_markers import fixture_journal
from tempfile import TemporaryDirectory
from corrected_starter_custody_frame import frame as custody_frame
from test_corrected_starter_acquisition import FH,U
import unittest,os
from hmac import digest
class Test(unittest.TestCase):
 def test_worker_actual_typed_issue_and_harvest_two_phase(self):
  if not os.getenv('ORIGINS_CORRECTED_RESOURCE_MARKERS_GOLDEN'):self.skipTest('actual marker fixture required')
  source=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();ib=IssueBook(WOODLAND,source,providers);hb=HarvestBook(WOODLAND,source,providers)
  key={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};owner,world,deployment,session,serial=map(U,(3,1,2,4,5));boot=U(777);scope=dict(stage=ib.sources.stage,geometry=ib.sources.geometry,packset=ib.sources.packset,world=world,deployment=deployment);fh=LiveOwnerEvidence(scope,boot,b'r'*32)
  with TemporaryDirectory() as d:
   f=CorrectedOwnerFenceJournal(Path(d)/'f',world,deployment,ib.sources.stage,ib.sources.geometry,ib.sources.packset,key,b'v'*32,fh);ij=IssueJournal(Path(d)/'i',ib,f,b'i'*32,create=True);site=next(v for v in hb.sites.values() if v.realm==1);mj,marker,markerProof=fixture_journal(Path(d)/'marker',hb.sources.stage,'STARTER',site.key);self.assertEqual((marker.world,marker.deployment),(world,deployment));hj=Journal(Path(d)/'h',hb,ij,f,b'h'*32,b'n'*32,marker_journal=mj,create=True);aa=StarterAdapters(ij,hj);fh.bind(aa);ww=Worker(Path(d)/'w',aa,f,b'r'*32,b'a'*32,explicit=True,create=True,live_evidence=fh)
   def frame(phase,nonce,now,request=None,plan=None,proof=None,proofTag=None):
    body=dict(scope=ww.scope,phase=phase,owner=owner,nonce=nonce,request=request,plan=plan,proof=proof,proofTag=proofTag,boot=boot,observed=json.loads(bytes.fromhex(proof))['tick'] if phase=='SAVED' else now);raw,tag=sign(LIVE,body,b'r'*32);ack,mac=ww.ingest(raw,tag,now);self.assertEqual(ww.ingest(raw,tag,now),(ack,mac));return auth(ack,mac,b'a'*32,ACK)
   q=Issue(owner,world,deployment,session,U(10),1,2,serial,100,0,'e'*64,'f'*64);r=dict(kind='TOOL_ISSUE',source=ib.identity,request=asdict(q),cells=[None]*41,gate='AUTHENTICATED_NATIVE_CLASS_COURT',noHistoricalTool=True)
   wrong=dict(scope=ww.scope,phase='REQUEST',owner=owner,nonce=q.nonce,request=r,plan=None,proof=None,proofTag=None,boot=U(778),observed=100)
   for domain,row,clock in ((LIVE,wrong,100),(LIVE,dict(wrong,boot=boot),113),(TRANSPORT,{k:v for k,v in wrong.items() if k not in ('boot','observed')},100)):
    payload,tag=sign(domain,row,b'r'*32)
    with self.assertRaises(ValueError):ww.ingest(payload,tag,clock)
   self.assertIsNone(f.outstanding(owner))
   a=frame('REQUEST',q.nonce,100,request=r);self.assertEqual(a['phase'],'RESERVED');p=plan_doc(a['plan']);a=frame('RESERVED_FROZEN',p.nonce,101,plan=p.body());self.assertEqual(a['phase'],'STARTED');a=frame('STARTED_FROZEN',p.nonce,102,plan=p.body());self.assertEqual(a['phase'],'DISPATCH');due=a['payload']['due'];doc=a['payload']['marker'];doc['nativeFileSha']='a'*64;raw=canonical(doc);tag=digest(ij.key,('origins/corrected-starter-acquisition/1/native'+'\0').encode()+raw,'sha256')
   a=frame('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=tag.hex());self.assertEqual(a['phase'],'SETTLED');self.assertIsNotNone(hj.head(owner));self.assertEqual(ij.custody(owner)['wearBefore'],12)
   old_frame,old_tag=custody_frame(hj,boot,mj.scope[2],1,due+1,[owner],b'z'*32)
   _,order=ij.row(p);inv=order.after;head=hj.custody(owner)
   for tick in (1000,1009,1018):
    qh=Hit(owner,world,deployment,session,U(99),site.key,marker.marker,markerProof,serial,head.issueSha,head.toolSha,0,head.uses,tick,0);qh=replace(qh,event=event_id(hb,qh));raw=canonical(hit_fields(hb,qh));tag=digest(hj.hit_key,(HIT+'\0').encode()+raw,'sha256');r=dict(kind='STARTER_HIT',source=hb.identity,request=asdict(qh),cells=[asdict(c) if c else None for c in inv],gate='AUTHENTICATED_NATIVE_DIRECT_STRIKE',observation=raw.hex(),observationTag=tag.hex())
    a=frame('REQUEST',qh.event,tick,request=r)
    if tick<1018:self.assertEqual(a['phase'],'OBSERVED')
   self.assertEqual(a['phase'],'RESERVED');p=plan_doc(a['plan']);a=frame('RESERVED_FROZEN',p.nonce,1019,plan=p.body());a=frame('STARTED_FROZEN',p.nonce,1020,plan=p.body());due=a['payload']['due'];doc=a['payload']['marker'];doc['nativeFileSha']='b'*64;raw=canonical(doc);tag=digest(hj.native_key,(WIRE+'\0').encode()+raw,'sha256')
   with self.assertRaises(ValueError):frame('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=('0'*64))
   a=frame('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=tag.hex());self.assertEqual(a['phase'],'SETTLED');self.assertEqual(hj.custody(owner).uses,9)
   latest_frame,latest_tag=custody_frame(hj,boot,mj.scope[2],2,due+1,[owner],b'z'*32)
   target=os.getenv('ORIGINS_PROFESSION_CUSTODY_FIXTURE')
   if target:Path(target).write_text(old_frame.hex()+':'+old_tag.hex()+'\n'+latest_frame.hex()+':'+latest_tag.hex()+'\n')
   ww.close();ww=Worker(Path(d)/'w',aa,f,b'r'*32,b'a'*32,explicit=True,live_evidence=fh);self.assertEqual(frame('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=tag.hex())['phase'],'SETTLED')
   # Exact immutable spool roundtrip of already settled native frame; no new grant.
   root=Path(d)/'spool';root.mkdir(mode=0o700);body=dict(scope=ww.scope,phase='SAVED',owner=owner,nonce=p.nonce,request=None,plan=p.body(),proof=raw.hex(),proofTag=tag.hex(),boot=boot,observed=due);envelope,et=sign(LIVE,body,b'r'*32);file=root/(h(envelope)+'.receipt');fd=os.open(file,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.write(fd,canonical(dict(raw=envelope.hex(),tag=et.hex())));os.close(fd);sp=Spool(root,ww);self.assertEqual(sp.drain(due+1),((h(envelope),'accepted'),));self.assertEqual(sp.drain(due+1),());ack=json.loads((root/(h(envelope)+'.ack')).read_bytes());self.assertEqual(auth(bytes.fromhex(ack['raw']),bytes.fromhex(ack['tag']),b'a'*32,ACK)['phase'],'SETTLED')
   from corrected_profession_runtime_views import RuntimeViews
   with self.assertRaises(ValueError):RuntimeViews(sp,mj.scope[2],ww.request_key)
   views=RuntimeViews(sp,mj.scope[2],b'z'*32)
   self.assertEqual(views.step(due+1,[owner])[1][0][:3],('starter-custody.cache','published',1));self.assertEqual(views.publish(due+2,[owner])[0][:3],('starter-custody.cache','published',2))
   cp=root/'starter-custody.cache';old=cp.read_bytes();cp.write_bytes(b'X'+old[1:]);self.assertEqual(views.publish(due+3,[owner])[0][1],'held');self.assertEqual(cp.read_bytes(),b'X'+old[1:]);cp.write_bytes(old)
   from corrected_profession_runtime_views import CLOCK
   clockkey=b'K'*32;clockpath=root/'profession-runtime.clock';clockdoc=dict(scope=dict(ww.scope,runtime=mj.scope[2]),boot=boot,sequence=1,observed=due+4,actors=[dict(owner=owner,session=session)])
   clockrequest=os.getenv('ORIGINS_PROFESSION_CLOCK_FIXTURE')
   if clockrequest:Path(clockrequest).write_bytes(canonical(clockdoc))
   def clock_wire(doc):
    raw=canonical([CLOCK,doc]);return digest(clockkey,raw,'sha256')+raw
   nativeclock=os.getenv('ORIGINS_PROFESSION_CLOCK_GOLDEN')
   clockbytes=Path(nativeclock).read_bytes() if nativeclock else clock_wire(clockdoc);self.assertEqual(clockbytes,clock_wire(clockdoc));clockpath.write_bytes(clockbytes);clockpath.chmod(0o600)
   clockviews=RuntimeViews(sp,mj.scope[2],b'z'*32,clock_key=clockkey)
   with self.assertRaises(ValueError):clockviews.step(due+4,[owner])
   self.assertEqual(clockviews.step_clock()[1][0][:3],('starter-custody.cache','published',3));self.assertEqual(clockviews.step_clock(),((),()))
   clockpath.write_bytes(clock_wire(dict(clockdoc,actors=[dict(owner=owner,session=U(888))])))
   with self.assertRaises(ValueError):clockviews.step_clock()
   clockpath.write_bytes(clock_wire(dict(clockdoc,sequence=2,observed=due+3)))
   with self.assertRaises(ValueError):clockviews.step_clock()
   clockpath.write_bytes(clock_wire(dict(clockdoc,sequence=2,observed=due+5,actors=[dict(owner=owner,session=owner)])))
   with self.assertRaises(ValueError):clockviews.step_clock()
   clockpath.write_bytes(clock_wire(dict(clockdoc,sequence=2,observed=due+5)));self.assertEqual(clockviews.step_clock()[1][0][:3],('starter-custody.cache','published',4))
   self.assertEqual(RuntimeViews(sp,mj.scope[2],b'z'*32,clock_key=clockkey).step_clock(),((),()))
   with self.assertRaises(ValueError):RuntimeViews(sp,mj.scope[2],b'z'*32)
   # Exact unstarted expiry before any native dispatch permits fresh hit nonce.
   _,past=hj.row(p);inv=past.inventoryAfter;head=hj.custody(owner)
   for tick in (2000,2009,2018):
    qh=replace(qh,tick=tick,event=U(99),uses=head.uses);qh=replace(qh,event=event_id(hb,qh));wire=canonical(hit_fields(hb,qh));tag=digest(hj.hit_key,(HIT+'\0').encode()+wire,'sha256');r=dict(kind='STARTER_HIT',source=hb.identity,request=asdict(qh),cells=[asdict(c) if c else None for c in inv],gate='AUTHENTICATED_NATIVE_DIRECT_STRIKE',observation=wire.hex(),observationTag=tag.hex());a=frame('REQUEST',qh.event,tick,request=r)
   expired=plan_doc(a['plan']);self.assertEqual(a['phase'],'RESERVED');a=frame('EXPIRE',expired.nonce,expired.expires+1,plan=expired.body());self.assertEqual(a['phase'],'EXPIRED');self.assertEqual(hj.custody(owner),head);self.assertIsNone(f.outstanding(owner))
   self.assertIsNotNone(hj.db.execute('SELECT 1 FROM worker_expired WHERE nonce=?',(expired.nonce,)).fetchone())
   for tick in (3000,3009,3018):
    qh=replace(qh,tick=tick,event=U(99));qh=replace(qh,event=event_id(hb,qh));wire=canonical(hit_fields(hb,qh));tag=digest(hj.hit_key,(HIT+'\0').encode()+wire,'sha256');r=dict(kind='STARTER_HIT',source=hb.identity,request=asdict(qh),cells=[asdict(c) if c else None for c in inv],gate='AUTHENTICATED_NATIVE_DIRECT_STRIKE',observation=wire.hex(),observationTag=tag.hex());a=frame('REQUEST',qh.event,tick,request=r)
   fresh=plan_doc(a['plan']);self.assertEqual(fresh.revision,expired.revision);self.assertNotEqual(fresh.nonce,expired.nonce)
   ww.close();hj.close();ij.close();mj.close();f.close()
if __name__=='__main__':unittest.main()
