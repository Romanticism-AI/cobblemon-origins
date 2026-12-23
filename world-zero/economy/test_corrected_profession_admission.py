"""Detached actual native RegionFile receipts, distinct complete roster and worker clock.
No purported authenticated player, active marker installation, or production signing."""
from corrected_profession_worker import *
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,WOODLAND
from corrected_starter_acquisition import Book as IssueBook
from corrected_starter_harvest_source import Book as HarvestBook
from corrected_food_source import Book as FoodBook
from corrected_workshop_paid import Book as WorkshopBook,Journal as WorkshopJournal
from corrected_lockbank_paid import Journal as LockbankJournal,Book as LockbankBook,MarkerJournal,MarkerSeat
from corrected_frostiron_paid import Journal as CommercialJournal,Book as CommercialBook
from corrected_frostiron_qualification import Journal as QualificationJournal
from corrected_resource_marker_journal import Book as MarkerBook,Journal as ResourceJournal,Seat as ResourceSeat,seal
from corrected_frostiron_transport import Lane as CommercialLane
from corrected_profession_aggregation import CommercialRanks
from corrected_capture_profession_progress import CaptureProfession
import corrected_capture_stock as stock
from test_corrected_capture_stock import U,H
from tempfile import TemporaryDirectory
import unittest
from corrected_recurring_tool_repair import Journal as Routine
from corrected_starter_parts import Journal as Parts
from corrected_workshop_transport import Lane as WorkshopLane
from corrected_profession_sources import CorrectedSources
from corrected_profession_admission import MarkerAdmission,EVENT,h
from corrected_profession_runtime_views import RuntimeViews,CLOCK
class AdmissionTest(unittest.TestCase):
 def test_combined_native_markers_boot_read_only_and_active_worker(self):
  path=os.getenv('ORIGINS_COMBINED_MARKERS_GOLDEN')
  if not path:self.skipTest('actual 22 distinct native combined marker receipts required')
  wood=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();cobble=Path(os.environ['ORIGINS_CORRECTED_COBBLEMON']).read_bytes()
  owner,world,deploy=map(U,(3,1,2));boot=U(777);keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))}
  ib=IssueBook(WOODLAND,wood,providers);hb=HarvestBook(WOODLAND,wood,providers);fb=FoodBook(WOODLAND,wood,providers);cb=CommercialBook(wood,providers);scope=dict(stage=cb.stage,geometry=cb.geometry,packset=cb.packset,world=world,deployment=deploy)
  with TemporaryDirectory() as tmp:
   d=Path(tmp);fh=LiveOwnerEvidence(scope,boot,b'R'*32);f=CorrectedOwnerFenceJournal(d/'shared',world,deploy,cb.stage,cb.geometry,cb.packset,keys,b'v'*32,fh)
   b=stock.Book(wood,providers,cobble);sk={k:bytes([100+i])*32 for i,k in enumerate(('registry','hit','native','debit','ball'))};reg=stock.sign(stock.REGISTRY,dict(scope=stock.mode_scope(f),source=b.identity,units={x:H(i+1) for i,x in enumerate(stock.ITEMS)},modeUnit=stock.MODE_UNIT),sk['registry']);sj=stock.Journal(d/'capture',b,f,*reg,sk,create=True);rank=CaptureProfession(sj)
   mb=MarkerBook(fb,hb,cb);mj=ResourceJournal(d/'markers',mb,world,deploy,'a'*64,b'm'*32,b'n'*32,create=True)
   ij=IssueJournal(d/'issue',ib,f,b'i'*32,create=True);hj=HarvestJournal(d/'harvest',hb,ij,f,b'h'*32,b'H'*32,marker_journal=mj,create=True)
   wb=WorkshopBook(WOODLAND,wood,providers,(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes());wj=WorkshopJournal(d/'workshop',wb,f,b'w'*32,create=True);kit=Parts(d/'parts',hj,wj,b'k'*32,service_keys=(b'p'*32,b'q'*32),create=True);routine=Routine(kit,b'a'*32,b'b'*32);lane=WorkshopLane(wj)
   lb=LockbankBook(WOODLAND,wood,providers);ls=MarkerSeat(world,deploy,cb.stage,cb.geometry,cb.packset,'a'*64,lb.identity,U(9300),U(9301),1,100,180);lm=MarkerJournal(d/'lockbank-marker',lb,world,deploy,'a'*64,b'L'*32,b'M'*32,create=True);lj=LockbankJournal(d/'lockbank',lb,f,lm,ls,b'N'*32,b'O'*32,create=True)
   progress=CommercialRanks(f,hj,lj,wj,capture=rank);cj=CommercialJournal(d/'commercial',cb,f,b'P'*32,b'Q'*32,progress=progress,create=True);qj=QualificationJournal(d/'qualification',cb,f,b'S'*32,marker_journal=mj,create=True);cj.attach_qualification(qj)
   fj=edible.Journal(d/'food',fb,f,b'F'*32,b'G'*32,marker_journal=mj,create=True);cooking=cook.CorrectedCookJournal(d/'cook',CorrectedSources(WOODLAND,wood,providers),f,b'C'*32,food=fj,create=True)
   aa=StarterAdapters(ij,hj,kit=kit,recurring=routine,workshop_lane=lane,commercial_lane=CommercialLane(cj),food=fj,cook_journal=cooking);fh.bind(aa);worker=Worker(d/'worker',aa,f,b'R'*32,b'A'*32,explicit=True,create=True,live_evidence=fh)
   private=d/'spool';private.mkdir(mode=0o700);spool=Spool(private,worker)
   rows=[json.loads(x.split('CORRECTED_RESOURCE_MARKER_GOLDEN ',1)[1]) for x in Path(path).read_text().splitlines() if 'CORRECTED_RESOURCE_MARKER_GOLDEN ' in x];self.assertEqual(len(rows),22)
   seats=[]
   for row in rows:
    doc=json.loads(row['seat']);doc.pop('schema');s=ResourceSeat(**doc);seats.append((s,seal(s,mj.key)))
   from dataclasses import replace
   for foreign in (seats[1][0].marker,world,deploy,boot):
    altered=replace(seats[0][0],marker=foreign)
    with self.assertRaises(ValueError):MarkerAdmission(d/'bad',spool,'a'*64,[(altered,seal(altered,mj.key)),*seats[1:]],b'V'*32,b'E'*32,create=True)
   offline_frame=None
   offline=os.getenv('ORIGINS_OFFLINE_RESOURCE_MARKER_CANDIDATE')
   if offline:
    from corrected_resource_marker_journal import OFFLINE_REVIEW
    import shutil
    source=Path(offline);target=d/'stopped-candidate';target.mkdir();shutil.copytree(source/'entities',target/'entities')
    offlinej=ResourceJournal(d/'offline-markers',mb,world,deploy,'a'*64,b'm'*32,b'n'*32,create=True,offline_review_key=b'D'*32)
    raw=(source/'candidate.json').read_bytes();tag=digest(b'D'*32,(OFFLINE_REVIEW+'\0').encode()+raw,'sha256')
    with self.assertRaises(ValueError):offlinej.import_reviewed_offline(raw,tag,target,seats)
    with self.assertRaises(ValueError):offlinej.import_reviewed_offline(raw,b'x'*32,target,seats,stopped=True)
    region=next((target/'entities').iterdir());original=region.read_bytes();region.write_bytes(original+b'corrupt')
    with self.assertRaises(ValueError):offlinej.import_reviewed_offline(raw,tag,target,seats,stopped=True)
    self.assertEqual(offlinej.db.execute('SELECT count(*) FROM marker').fetchone()[0],0);region.write_bytes(original)
    self.assertEqual(offlinej.import_reviewed_offline(raw,tag,target,seats,stopped=True),22)
    self.assertEqual(len({offlinej.durable(s,t) for s,t in seats}),22)
    with self.assertRaises(ValueError):offlinej.import_reviewed_offline(raw,tag,target,seats,stopped=True)
    offlinej.close()
    with self.assertRaises(ValueError):ResourceJournal(d/'offline-markers',mb,world,deploy,'a'*64,b'm'*32,b'n'*32)
    offlinej=ResourceJournal(d/'offline-markers',mb,world,deploy,'a'*64,b'm'*32,b'n'*32,offline_review_key=b'D'*32)
    self.assertEqual(len({offlinej.durable(s,t) for s,t in seats}),22)
    # Independent marker admission consumes actual durable OFF companion rows
    # without issuing live absence/claim/insert events, even beyond old windows.
    hj.marker_journal=fj.marker_journal=qj.marker_journal=offlinej
    imported=MarkerAdmission(d/'offline-events',spool,'a'*64,seats,b'V'*32,b'E'*32,create=True)
    offraw,offtag=imported.frame(4,10000,[])
    self.assertEqual({r['phase'] for r in json.loads(offraw)[1]['markers']},{'DURABLE'})
    self.assertEqual(imported.db.execute('SELECT count(*) FROM events').fetchone()[0],0)
    offline_frame=offtag+offraw;imported.close();hj.marker_journal=fj.marker_journal=qj.marker_journal=mj;offlinej.close()
   admission=MarkerAdmission(d/'events',spool,'a'*64,seats,b'V'*32,b'E'*32,create=True)
   views=RuntimeViews(spool,'a'*64,b'J'*32,commercial_key=b'Z'*32,recurring_key=b'B'*32,food_key=b'X'*32,cook_key=b'K'*32,clock_key=b'T'*32,marker_admission=admission)
   def event(i,phase,tick,proof=None,tag=None):
    s,t=seats[i];raw=canonical([EVENT,dict(scope=admission.scope,boot=boot,phase=phase,seat=s.fields(),seatTag=t.hex(),observed=tick,proof=proof,proofTag=tag)]);return raw,digest(admission.event_key,raw,'sha256')
   def clock(seq,tick,actors=[]):
    raw=canonical([CLOCK,dict(scope=admission.scope,boot=boot,sequence=seq,observed=tick,actors=actors)]);p=private/'profession-runtime.clock';p.write_bytes(digest(b'T'*32,raw,'sha256')+raw);p.chmod(0o600)
   raw,tag=event(0,'ABSENT',100);p=private/(h(raw)+'.marker-event');p.write_bytes(canonical(dict(raw=raw.hex(),tag=tag.hex())));p.chmod(0o600)
   clock(1,100);result=views.step_clock(read_only=True);self.assertEqual(result[0],());self.assertEqual(len(result[1]),6);self.assertTrue(all(r[1]=='published' for r in result[1]),result)
   self.assertEqual(admission.db.execute('SELECT count(*) FROM events').fetchone()[0],0)
   first=(private/'profession-admission.cache').read_bytes();self.assertEqual({r['phase'] for r in json.loads(first[32:])[1]['markers']},{'AUTHORIZED'})
   clock(2,100);result=views.step_clock();self.assertEqual(result[0][0][1],'accepted')
   for i in range(1,22):self.assertEqual(admission.ingest(*event(i,'ABSENT',100),100),'accepted')
   self.assertEqual({r['phase'] for r in json.loads(admission.frame(2,181,[])[0])[1]['markers']},{'HELD'})
   for i,row in enumerate(rows):self.assertEqual(admission.ingest(*event(i,'SAVED',101,row['raw'].encode().hex(),row['tag']),101),'accepted')
   self.assertEqual(admission.ingest(*event(0,'SAVED',101,rows[0]['raw'].encode().hex(),rows[0]['tag']),101),'accepted')
   clock(3,101);result=views.step_clock();self.assertTrue(all(r[1]=='published' for r in result[1]),result);final=(private/'profession-admission.cache').read_bytes();self.assertEqual({r['phase'] for r in json.loads(final[32:])[1]['markers']},{'DURABLE'})
   self.assertEqual(admission.db.execute('SELECT count(*) FROM events WHERE accepted=1').fetchone()[0],44)
   with self.assertRaises(ValueError):admission.ingest(raw,b'x'*32,101)
   clock(4,102,[dict(owner=owner,session=U(4))])
   with self.assertRaises(ValueError):views.step_clock(read_only=True)
   out=os.getenv('ORIGINS_PROFESSION_ADMISSION_CACHE_FIXTURE')
   if out:Path(out).write_text('\n'.join(x[32:].hex()+':'+x[:32].hex() for x in ((first,final) if offline_frame is None else (first,final,offline_frame))))
   admission.close();worker.close();qj.close();cj.close();cooking.close();fj.close();lj.close();lm.close();wj.close();hj.close();ij.close();mj.close();sj.close();f.close()
if __name__=='__main__':unittest.main()
