"""Exact corrected Articuno source and V2 worker commercial lifecycle.
Precursor copper/refine and native input phase signatures are detached
fixtures; actual native commercial same-root golden optionally supplied."""
from corrected_profession_worker import *
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,WOODLAND
from corrected_starter_acquisition import Book as IssueBook
from corrected_starter_harvest_source import Book as HarvestBook
from corrected_food_source import Book as FoodBook
from corrected_workshop_paid import Book as WorkshopBook,Journal as WorkshopJournal
from corrected_lockbank_paid import Journal as LockbankJournal,Book as LockbankBook,MarkerJournal,MarkerSeat
from corrected_frostiron_paid import Journal as CommercialJournal,Book as CommercialBook,Seat as CommercialSeat,LANES as COMMERCIAL_LANES,OBS as COMMERCIAL_OBS,NATIVE as COMMERCIAL_NATIVE,seat_fields
from corrected_frostiron_qualification import Journal as QualificationJournal,Hit as QualificationHit,HIT as QUALIFICATION_HIT,event as qualification_event,fields as qualification_fields,FACES
from corrected_resource_marker_journal import Book as MarkerBook,Journal as ResourceJournal,Seat as ResourceSeat,seal
from corrected_frostiron_transport import Lane as CommercialLane
from corrected_frostiron_runtime_frame import frame as commercial_frame, publish as commercial_publish
from corrected_profession_aggregation import CommercialRanks
from corrected_capture_profession_progress import CaptureProfession
from corrected_starter_acquisition import Journal as IssueJournal
from corrected_starter_harvest import Journal as HarvestJournal
import corrected_capture_stock as stock
from test_corrected_capture_stock import Host as StockHost,U,H
from test_corrected_resource_markers import Host as MarkerHost,fixture_journal
from iceglass_slot_plan import InventorySlots
from tempfile import TemporaryDirectory
from dataclasses import replace
import unittest
class Test(unittest.TestCase):
 def test_paid_qualification_tool_ore_forge_native_transport(self):
  path=os.getenv('ORIGINS_COMMERCIAL_MARKERS_GOLDEN')
  if not path:self.skipTest('actual native corrected commercial marker fixture required')
  wood=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();cobble=Path(os.environ['ORIGINS_CORRECTED_COBBLEMON']).read_bytes()
  owner,world,deploy,session,serial=map(U,(3,1,2,4,5));boot=U(777);keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))}
  ib=IssueBook(WOODLAND,wood,providers);hb=HarvestBook(WOODLAND,wood,providers);cb=CommercialBook(wood,providers);scope=dict(stage=cb.stage,geometry=cb.geometry,packset=cb.packset,world=world,deployment=deploy)
  with TemporaryDirectory() as tmp:
   d=Path(tmp);shost=StockHost();shost.state=stock.Snapshot(owner,world,'Articuno',6,1,1,0,None,(None,)*41,(0,0,0,0));f=CorrectedOwnerFenceJournal(d/'shared',world,deploy,cb.stage,cb.geometry,cb.packset,keys,b'v'*32,shost)
   # Rank precursor actual exact source ledger. No commercial rank setter.
   b=stock.Book(wood,providers,cobble);sk={k:bytes([100+i])*32 for i,k in enumerate(('registry','hit','native','debit','ball'))};reg=stock.sign(stock.REGISTRY,dict(scope=stock.mode_scope(f),source=b.identity,units={x:H(i+1) for i,x in enumerate(stock.ITEMS)},modeUnit=stock.MODE_UNIT),sk['registry']);sj=stock.Journal(d/'capture',b,f,*reg,sk,create=True);shost.ledger=sj;sj.enroll(shost,owner);rank=CaptureProfession(sj);rev=0
   node=next(k for k,v in b.nodes.items() if v['realm']=='Articuno' and v['resource']==stock.RAW)
   def pay(action,source,nonce,tick):
    nonlocal rev
    rev+=1;o=stock.order(b,shost.state,nonce,action,source,0,tick,None,sj.units);p=Plan(cb.stage,cb.geometry,cb.packset,world,deploy,owner,session,nonce,'CAPTURE_STOCK',rev,tick,tick+80,stock.intent(b,o));sj.prepare(shost,p,o);tag=digest(keys[p.lane],FENCE+b'PLAN\0'+canonical(p.body()),'sha256');f.reserve(p,tag,tick);f.start(p,tag,tick);sj.start(shost,p);r,_=sj._row(p);saved=tick+40 if action=='blacksmith_refine' else tick+1;shost.wire=stock.sign(stock.NATIVE,dict(sj.fields(p,o,r,saved),nativeFileSha=H(10000+rev)),sk['native']);shost.state=o.after;v=sj.recover(shost,p);f.settle(v,digest(keys[p.lane],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256'))
   for i in range(20):
    base=1000+i*1250
    for t in (base,base+6,base+12):
     nonce=stock.hit_event(b.geometry,owner,session,node,U(9000),t);raw,tag=stock.sign(stock.HIT,dict(scope=stock.mode_scope(f),source=b.identity,actor=owner,session=session,event=nonce,node=node,marker=U(9000),tick=t),sk['hit']);hit=sj.nursery_hit(shost,raw,tag)
    pay('harvest_raw_copper',hit,nonce,t)
   for i in range(8):pay('blacksmith_refine',H(800),U(100+i),27000+i*100)
   self.assertEqual((rank.calculate(owner).minerXP,rank.calculate(owner).smithXP),(100,40))
   ij=IssueJournal(d/'issue',ib,f,b'i'*32,create=True);site=next(v for v in hb.sites.values() if v.realm==1);smj,_,_=fixture_journal(d/'starterMarker',WOODLAND,'STARTER',site.key);hj=HarvestJournal(d/'harvest',hb,ij,f,b'h'*32,b'n'*32,marker_journal=smj,create=True)
   wb=WorkshopBook(WOODLAND,wood,providers,(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes());wj=WorkshopJournal(d/'workshop',wb,f,b'w'*32,create=True)
   lb=LockbankBook(WOODLAND,wood,providers);ls=MarkerSeat(world,deploy,cb.stage,cb.geometry,cb.packset,'a'*64,lb.identity,U(9300),U(9301),1,100,180);lm=MarkerJournal(d/'lockbank-marker',lb,world,deploy,'a'*64,b'L'*32,b'M'*32,create=True);lj=LockbankJournal(d/'lockbank',lb,f,lm,ls,b'N'*32,b'O'*32,create=True)
   progress=CommercialRanks(f,hj,lj,wj,capture=rank);cj=CommercialJournal(d/'commercial',cb,f,b'P'*32,b'Q'*32,progress=progress,create=True)
   mb=MarkerBook(FoodBook(WOODLAND,wood,providers),hb,cb);mh=MarkerHost();mj=ResourceJournal(d/'commercialMarker',mb,world,deploy,'a'*64,b'm'*32,b'n'*32,create=True);seats={}
   rows=[json.loads(x.split('CORRECTED_RESOURCE_MARKER_GOLDEN ',1)[1]) for x in Path(path).read_text().splitlines() if 'CORRECTED_RESOURCE_MARKER_GOLDEN ' in x];self.assertEqual(len(rows),4)
   for row in rows:
    doc=json.loads(row['seat']);doc.pop('schema');s=ResourceSeat(**doc);tag=seal(s,b'm'*32);mj.prepare(mh,s,tag);mj.claim(mh,s,tag,100);mj.observe(mh,s,tag,101);proof=mj.recover(mh,s,tag,row['raw'].encode(),bytes.fromhex(row['tag']));seats[s.site]=(s,proof)
   qj=QualificationJournal(d/'qualification',cb,f,b'S'*32,marker_journal=mj,create=True);cj.attach_qualification(qj);lane=CommercialLane(cj);aa=StarterAdapters(ij,hj,commercial_lane=lane);fh=LiveOwnerEvidence(scope,boot,b'R'*32);f.host=fh;fh.bind(aa);worker=Worker(d/'worker',aa,f,b'R'*32,b'A'*32,explicit=True,create=True,live_evidence=fh)
   def send(phase,nonce,now,request=None,plan=None,proof=None,proofTag=None):
    observed=json.loads(bytes.fromhex(proof))['tick'] if phase=='SAVED' else now
    raw,tag=sign(LIVE,dict(scope=scope,phase=phase,owner=owner,nonce=nonce,request=request,plan=plan,proof=proof,proofTag=proofTag,boot=boot,observed=observed),b'R'*32);ack,mac=worker.ingest(raw,tag,now);return auth(ack,mac,b'A'*32,ACK)
   for i,face in enumerate(FACES):
    marker,proof=seats[face]
    for t in (30000+i*100,30006+i*100,30012+i*100):
     q=QualificationHit(owner,world,deploy,session,U(999),marker.marker,proof,face,t,0,6,H(700),H(701));q=replace(q,event=qualification_event(cb,q));raw=canonical(qualification_fields(cb,q));tag=digest(qj.key,(QUALIFICATION_HIT+'\0').encode()+raw,'sha256');r=dict(kind='FROSTIRON_SAMPLE',source=cb.identity,request=asdict(q),observation=raw.hex(),observationTag=tag.hex());self.assertEqual(send('REQUEST',q.event,t,request=r)['phase'],'OBSERVED')
   qual=qj.qualifications(owner);self.assertEqual(len(set(qual)),3)
   inventory=InventorySlots(owner,session,world,0,0,(None,)*41);native_cases=[]
   def commercial(action,clock,nonce,grade=1):
    nonlocal inventory
    xp=progress.commercial_xp(owner,cj);marker,proof=seats['commercial'];q=CommercialSeat(owner,world,deploy,session,nonce,serial,clock,action,grade,marker.marker if action=='harvest' else None,0,6,*xp,qual,H(701));raw=canonical(seat_fields(cb,q));tag=digest(cj.obs_key,(COMMERCIAL_OBS+'\0').encode()+raw,'sha256');r=dict(kind='FROSTIRON_COMMERCIAL',source=cb.identity,request=asdict(q),snapshot=asdict(inventory),observation=raw.hex(),observationTag=tag.hex(),markerProof=proof if action=='harvest' else None);a=send('REQUEST',nonce,clock,request=r)
    if a['phase']=='OBSERVED':return
    p=plan_doc(a['plan']);a=send('RESERVED_FROZEN',nonce,clock+1,plan=p.body());a=send('STARTED_FROZEN',nonce,clock+2,plan=p.body());self.assertEqual(a['phase'],'DISPATCH');payload=a['payload'];doc=payload['marker'];due=payload['due'];native_cases.append(dict(fields=doc.copy(),plan=p.body(),before=payload['order']['projection']['before'],after=payload['order']['projection']['after']))
    fixture=os.getenv('ORIGINS_COMMERCIAL_TRANSPORT_GOLDEN')
    if fixture:
     rows=[json.loads(line.split('CORRECTED_COMMERCIAL_GOLDEN ',1)[1]) for line in Path(fixture).read_text().splitlines() if 'CORRECTED_COMMERCIAL_GOLDEN ' in line]
     native=rows[len(native_cases)-1];raw=native['raw'].encode();tag=bytes.fromhex(native['tag']);saved=json.loads(raw);saved.pop('nativeFileSha');self.assertEqual(canonical(saved),canonical(doc))
    else:doc['nativeFileSha']=H(20000+len(native_cases));raw=canonical(doc);tag=digest(cj.native_key,(COMMERCIAL_NATIVE+'\0').encode()+raw,'sha256')
    self.assertEqual(send('SAVED',nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=tag.hex())['phase'],'SETTLED')
    _,order=cj.row(p);inventory=order.projection.after
   commercial('issue',31000,U(9400))
   for base in (32000,33000):
    for k in range(3):commercial('harvest',base+k*9,U(base+k))
   self.assertEqual(cj.effective_current(owner).credits,(0,0,2,0,0,0))
   commercial('smelt',34000,U(9500),3);commercial('repair',34100,U(9501),3)
   self.assertEqual(cj.effective_current(owner).uses,18);self.assertEqual(cj.effective_current(owner).credits,(0,)*6);self.assertEqual(progress.commercial_xp(owner,cj),(118,64))
   raw,tag=commercial_frame(cj,boot,'a'*64,1,35000,[owner],b'Z'*32);self.assertEqual(json.loads(raw)[1]['ranks'][0]['miner'],118)
   import tempfile
   with tempfile.TemporaryDirectory() as private:
    path=Path(private)/'frostiron-runtime.cache'
    self.assertEqual(commercial_publish(path,cj,boot,'a'*64,1,35000,[owner],b'Z'*32),len(raw));self.assertEqual(path.read_bytes(),tag+raw);self.assertEqual(path.stat().st_mode&0o777,0o600)
   from corrected_profession_runtime_views import RuntimeViews
   private=Path(d)/'actual-spool-views';private.mkdir(mode=0o700);views=RuntimeViews(Spool(private,worker),'a'*64,b'X'*32,commercial_key=b'Z'*32)
   self.assertEqual([(a,b,c) for a,b,c,_ in views.step(35000,[owner])[1]],[('starter-custody.cache','published',1),('frostiron-runtime.cache','published',1)])
   self.assertEqual([(a,b,c) for a,b,c,_ in views.publish(35001,[owner])],[('starter-custody.cache','published',2),('frostiron-runtime.cache','published',2)])
   out=os.getenv('ORIGINS_COMMERCIAL_TRANSPORT_FIXTURE')
   if out:Path(out).write_bytes(canonical(native_cases))
   cache=os.getenv('ORIGINS_COMMERCIAL_RUNTIME_CACHE_FIXTURE')
   if cache:Path(cache).write_text(raw.hex()+':'+tag.hex())
   worker.close();qj.close();mj.close();cj.close();lj.close();lm.close();wj.close();hj.close();smj.close();ij.close();sj.close();f.close()
if __name__=='__main__':unittest.main()
