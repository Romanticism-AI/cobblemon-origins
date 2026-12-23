"""Detached signed fixtures in real corrected physical and stock SQLite; no
actual native spawn, debit, capture, or world artifact claimed."""
import unittest,tempfile,hmac,json,sys,gzip
from dataclasses import replace
from pathlib import Path
from uuid import UUID
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','runtime','continental','platform','qa','fishing')]
import corrected_capture_stock as stock
from corrected_owner_fence import LANES,DOMAIN,WOODLAND,GEOMETRY,PACKSET
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,POLICY as BASE_POLICY,GEOMETRY as BASIS,PAIR,SOLO
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PHYSICAL,CAPTURE,ORDINARY,MODES
from selected_ordinary_population import POLICY_PATH,POLICY_PIN
from corrected_capture_population import *
from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact,STAGE
from corrected_capture_worker import Worker,DOMAIN as TRANSPORT,ACK as TRANSPORT_ACK,CONTROL as TRANSPORT_CONTROL,THROW_READY
sys.path.insert(0,str(WORLD/'wildlife/native'))
from test_saved_absence import root,compound,integer,long,region,ordinary
from test_capture_save_artifact import party,pc,member,field as nfield,num,string as nstring,compound as ncompound
from corrected_capture_request_journal import Journal as Requests,REQUEST as PLAYER_REQUEST
from corrected_capture_miss_return import Journal as ReturnLedger,SAVE as RETURN_SAVE
from corrected_capture_return_offer import Journal as ReturnOffers,DROP,READY as RETURN_READY,ACK as RETURN_ACK
from corrected_capture_custody_clear import Journal as Custody,MARKER,marker_fields,CLEAR_PERMIT,CLEAR_STORE,CLEAR_ACK
U=lambda n:str(UUID(int=n));X=lambda n:UUID(int=n).hex;H=lambda n:format(n,'064x');K=lambda n:bytes([n])*32
class Host:
 def __init__(self):self.state=stock.Snapshot(U(1),U(2),'Articuno',3,1,1,0,None,(None,)*41,(0,0,0,0))
 def snapshot(self,*a):return self.state
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def independently_durable_lane_commit(self,r):
  try:return self.stock.durable(r.plan)==r
  except ValueError:return hasattr(self,'return_ledger') and self.return_ledger.durable(r.plan)==r
 def fresh_corrected_stock(self,*a):return True
 def exact_corrected_nursery_hit(self,*a):return True
 def exact_corrected_stock_preflight(self,*a):return True
 def exact_corrected_stock_reserved(self,*a):return True
 def exact_corrected_stock_started(self,*a):return True
 def actual_corrected_stock_receipt(self,*a):return self.wire
 def exact_corrected_stock_same_file(self,*a):return True
 def exact_native_capture_prepare(self,*a):return True
 def exact_native_capture_insertion(self,*a):return True
 def exact_native_capture_bound(self,*a):return True
 def current_native_custody_clear_actor(self,*a):return True
 def current_capture_request(self,*a):return True
 def current_native_return_drop(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def exact_corrected_miss_projected(self,*a):return True
 def exact_corrected_miss_pickup_started(self,*a):return True
 def actual_corrected_return_save(self,*a):return self.return_wire
 def exact_corrected_return_same_file(self,*a):return True
class Test(unittest.TestCase):
 def test_failure_actual_debit_to_physical_retirement(self):self.exercise(False)
 def test_success_actual_custody_marker_clear(self):self.exercise(True)
 def test_true_native_missed_drop_return_and_retire(self):self.exercise(False,True)
 def test_exact_unstarted_missed_return_expiry_retains_stock(self):self.exercise(False,True,True)
 def test_actual_worker_private_source_and_same_file_settlement(self):self.exercise(False,worker_host=True)
 def test_actual_worker_private_native_missed_return(self):self.exercise(False,True,worker_host=True)
 def test_actual_worker_exact_expired_return(self):self.exercise(False,True,True,worker_host=True)
 def test_bounded_scheduler_retirement_custody_ack(self):self.exercise(True,scheduler=True)
 def exercise(self,success,missed=False,expired=False,worker_host=False,scheduler=False):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);host=Host();lane={k:K(i+1) for i,k in enumerate(sorted(LANES))}
   sk={k:K(100+i) for i,k in enumerate(('registry','hit','native','debit','ball'))}
   book=object.__new__(stock.Book);book.stage=WOODLAND;book.geometry=GEOMETRY[WOODLAND];book.packset=PACKSET;book.identity=H(700)
   book.nodes={f'n{i}':dict(realm='Articuno',resource=stock.APR if i<4 else stock.RAW) for i in range(5)}
   shared=stock.CorrectedOwnerFenceJournal(d/'fence',U(2),U(4),WOODLAND,GEOMETRY[WOODLAND],PACKSET,lane,K(90),host)
   reg=stock.sign(stock.REGISTRY,dict(scope=stock.mode_scope(shared),source=book.identity,units={x:H(i+1) for i,x in enumerate(stock.ITEMS)},modeUnit=stock.MODE_UNIT),sk['registry'])
   ledger=stock.Journal(d/'stock',book,shared,*reg,sk,create=True);host.stock=ledger;ledger.enroll(host,U(1))
   def prepare_action(action,source,nonce,tick,rev,target=None):
    o=stock.order(book,host.state,nonce,action,source,0,tick,target,ledger.units)
    p=stock.Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,U(2),U(4),U(1),U(3),nonce,'CAPTURE_STOCK',rev,tick,tick+80,stock.intent(book,o))
    ledger.prepare(host,p,o);seal=hmac.digest(lane['CAPTURE_STOCK'],DOMAIN+b'PLAN\0'+stock.canonical(p.body()),'sha256');shared.reserve(p,seal,tick);return p,o,seal
   def finish(p,o,seal,tick,started=False):
    if not started:shared.start(p,seal,tick);ledger.start(host,p)
    r,_=ledger._row(p);saved=tick+40 if o.action in ('blacksmith_refine','artisan_assemble') else tick+1;fields=ledger.fields(p,o,r,saved);host.wire=stock.sign(stock.NATIVE,dict(fields,nativeFileSha=H(1000+p.revision)),sk['native']);host.state=o.after
    receipt=ledger.recover(host,p);shared.settle(receipt,hmac.digest(lane['CAPTURE_STOCK'],DOMAIN+b'SETTLE\0'+stock.canonical(receipt.body()),'sha256'))
   for i in range(5):
    for n in range(3):
     t=100+i*60+n*6;nonce=stock.hit_event(book.geometry,U(1),U(3),f'n{i}',U(900+i),t);raw,tag=stock.sign(stock.HIT,dict(scope=stock.mode_scope(shared),source=book.identity,actor=U(1),session=U(3),event=nonce,node=f'n{i}',marker=U(900+i),tick=t),sk['hit']);src=ledger.nursery_hit(host,raw,tag)
    p,o,k=prepare_action('harvest_apricorn' if i<4 else 'harvest_raw_copper',src,nonce,t,i+1);finish(p,o,k,t)
   for rev,act,t in ((6,'blacksmith_refine',400),(7,'artisan_assemble',460)):
    p,o,k=prepare_action(act,H(30+rev),U(200+rev),t,rev);finish(p,o,k,t)
   self.assertEqual(host.state.credits,(0,0,0,4))
   scope=dict(deployment=X(4),world=X(2),archive=GEOMETRY[WOODLAND],stage=WOODLAND,packset=PACKSET,policy=BASE_POLICY,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
   jk={k:K(i+120) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
   dep,dt=wrap(DEPLOYMENT,dict(scope=scope,keys={k:digest(v) for k,v in jk.items()},issued=100,expires=10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=H(1),rawWitnessRetentionSha=H(2),puzzleInstallationSha=H(3),nativeHostProofSha=H(4)),K(130))
   j=SelectedJournal(d/'selected',dep,dt,K(130),jk,100,explicit=True)
   a,at=wrap(PHYSICAL,dict(scope=scope,policySha=POLICY_PIN,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(K(132)),modes=sorted(MODES),issued=100,expires=9999),K(131))
   physical=CorrectedPhysicalModeFence(j,a,at,K(131),K(132),100,explicit=True)
   keys={name:K(i+150) for i,name in enumerate(('prepared','generation','witness','debit','outcome','miss','removal','flush','store','saved','permit'))};keys['debit']=sk['debit']
   a,at=wrap(APPROVAL,dict(scope=ledger.scope,policySha=POLICY_PIN,physicalApproval=physical.approvalPin,stockSource=book.identity,review='explicit-corrected-native-capture-only-no-activation',keys={k:digest(v) for k,v in keys.items()},nativeHostSha=H(9000),issued=100,expires=9999),K(169))
   returns=ReturnLedger(ledger,K(186),keys['miss'],K(187)) if missed else None
   if missed:host.return_ledger=returns
   capture=CorrectedCapturePopulation(j,physical,ledger,POLICY_PATH.read_bytes(),a,at,K(169),keys,100,returns=returns,explicit=True)
   return_offers=ReturnOffers(capture,K(188),explicit=True) if missed else None
   host.authorize_capture_return_plan=lambda plan,o,raw:hmac.digest(lane['CAPTURE_STOCK'],DOMAIN+b'PLAN\0'+stock.canonical(plan.body()),'sha256')
   host.authorize_capture_return_settlement=lambda rec:hmac.digest(lane['CAPTURE_STOCK'],DOMAIN+b'SETTLE\0'+stock.canonical(rec.body()),'sha256')
   worker=CorrectedCaptureSavedArtifact(capture,K(180),K(181),explicit=True)
   custody=Custody(capture,worker,K(182),K(183),K(184),explicit=True) if success else None
   requests=Requests(capture,K(185),explicit=True);host.authorize_capture_stock_plan=lambda plan,o,raw:hmac.digest(lane['CAPTURE_STOCK'],DOMAIN+b'PLAN\0'+stock.canonical(plan.body()),'sha256')
   spool=d/'receipts';spool.mkdir(mode=0o700);transport=Worker(capture,spool,host,insertion_lead=2,projection_key=K(199),projection_key_pin=digest(K(199)),explicit=True)
   def receipt(kind,raw,tag,now):
    ser=digest(raw);path=spool/(ser+'.receipt');body=canonical([TRANSPORT,dict(kind=kind,serial=ser,raw=raw.hex(),tag=macstr(tag))])
    if path.exists():self.assertEqual(path.read_bytes(),body)
    else:path.write_bytes(body);path.chmod(0o600)
    return transport.ingest(ser,now)
   slot=next(k for k,v in capture.sites.items() if v['realm']=='Articuno' and v['level']<=3 and v['regionalMilestoneFloor']==0);site=capture.sites[slot]
   if worker_host:
    # Detached exact signed native transport, NOT a live client. Empty SQL
    # profession lanes are intentional; actual capture contribution is read.
    import sqlite3
    from corrected_profession_aggregation import CommercialRanks,Starter,Lockbank,Workshop
    from corrected_capture_profession_progress import CaptureProfession
    from corrected_capture_runtime_worker_host import Host as ActualHost,PROFILE_FILE,STAGE_FILE,STOCK_FILE
    from corrected_capture_snapshot_source import Authority as SnapshotAuthority,Spool as SnapshotSpool,DOMAIN as SNAPSHOT
    from corrected_capture_actor_gate import Authority as GateAuthority,DOMAIN as GATE,ORIGIN
    from dataclasses import asdict
    empty=[]
    for typ,sql in ((Starter,'CREATE TABLE heads(owner,head); CREATE TABLE orders(owner,phase,scope);'),(Lockbank,'CREATE TABLE owners(owner,head); CREATE TABLE orders(owner,phase,scope);'),(Workshop,'CREATE TABLE owners(owner,revision,last_nonce,progress);')):
     x=object.__new__(typ);x.shared=shared;x.db=sqlite3.connect(':memory:');x.db.executescript(sql);empty.append(x)
    ranks=CommercialRanks(shared,*empty,capture=CaptureProfession(ledger,returns));gate=GateAuthority(capture,K(190),K(191),K(192),explicit=True);source=SnapshotAuthority(gate,ledger,ranks,K(193),explicit=True)
    profdir,stockdir,stagedir,snapdir,live=[d/n for n in ('profiles','proofs','stage','snapshots','native-live')]
    for path in (profdir,stockdir,stagedir,snapdir,live):path.mkdir(mode=0o700)
    snapsp=SnapshotSpool(source,snapdir,explicit=True);actual=ActualHost(capture,snapsp,worker,profdir,spool,stockdir,stagedir,live,X(999),explicit=True)
    transport.host=actual;shared.host=actual
    if missed:
     from corrected_capture_runtime_worker_host import EXPIRY,EXPIRY_FILE
     expirydir=d/'expiry';expirydir.mkdir(mode=0o700);actual.bind_return_expiry(expirydir,K(195),explicit=True)
    from corrected_capture_worker_bundle import Bundle
    from corrected_capture_runtime_loop import ClockSource,Loop,DOMAIN as CLOCK,FILE as CLOCK_FILE
    clockdir=d/'clock';clockdir.mkdir(mode=0o700);control=d/'control';control.mkdir(mode=0o700)
    bundle=Bundle(transport,worker,control,gate,explicit=True);clock=ClockSource(actual,clockdir,K(194),explicit=True);loop=Loop(actual,bundle,clock,explicit=True)
    def put(path,domain,v):
     path.write_bytes(canonical([domain,v]));path.chmod(0o600)
    st=live.stat();native_stage,nt=wrap(STAGE,dict(scope=ledger.scope,boot=X(999),policySha=POLICY_PIN,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=515,expiresTick=700,nativeInstallationProofSha=H(9000)),K(180))
    put(stagedir/'current.stage',STAGE_FILE,dict(raw=native_stage.hex(),tag=nt));self.assertEqual(loop.bootstrap_read_only(),1)
    from corrected_capture_runtime_loop import BOOTSTRAP
    br,bt=wrap(BOOTSTRAP,dict(scope=ledger.scope,boot=X(999),tick=516,callbackTick=1),K(194));put(clockdir/'current.clock',CLOCK_FILE,dict(raw=br.hex(),tag=bt))
    self.assertEqual(loop.control_step(),2)
    boot_bundle=json.loads((control/'current.bundle').read_bytes())[1];boot_body=json.loads(bytes.fromhex(boot_bundle['raw']))[1]
    self.assertEqual((boot_body['actorGates'],boot_body['actions'],boot_body['observed']),([],[],516))
    def observation(t,phase='UNLOCKED',plan=None,state=None):
     if state is None:state=host.state
     profile=dict(scope=scope,actor=X(1),session=X(3),realm='articuno',role=1,characterLevel=3,xp=3,profileRevision=5,phase='PAID',observed=t,nativeProfileSha=H(800),playerFileSha=H(801))
     pr,pt=wrap(ORIGIN,profile,K(190));put(profdir/(U(1)+'.profile'),PROFILE_FILE,dict(kind='origin',raw=pr.hex(),tag=pt))
     gr,gt=gate.issue(pr,pt,'origin',t);g=auth(gr,gt,K(192),GATE)
     j.db.execute('INSERT OR IGNORE INTO corrected_capture_actor_gate_issued VALUES(?,?,?,?,?)',(digest(gr),X(1),g['expires'],gr,gt))
     v=dict(scope=ledger.scope,owner=U(1),session=U(3),realm='Articuno',level=3,profileSha=H(800),gateSha=digest(gr),tick=t,selected=0,revision=state.revision,lastNonce=state.last_nonce,credits=list(state.credits),inventorySha=stock.inventory_digest(state),units=ledger.units,phase=phase,plan=None if plan is None else plan.body(),cells=[None if x is None else asdict(x) for x in state.cells])
     sr,st=wrap(SNAPSHOT,v,K(193));put(snapdir/(U(1)+'.snapshot'),'ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SNAPSHOT-FILE-V1',dict(raw=sr.hex(),tag=st));actual.current_capture_worker_stage(auth(native_stage,nt,K(180),STAGE),t)
     return g
    g=observation(520);self.assertEqual(actual.snapshot(U(1)),host.state)
    # Exact earned TitleCase is a different native signed source kind.
    from corrected_capture_actor_gate import EARNED
    profile_path=profdir/(U(1)+'.profile');origin_bytes=profile_path.read_bytes()
    ep=dict(scope=scope,actor=X(1),session=X(3),realm="Articuno",role=1,characterLevel=3,xp=3,profileRevision=1,phase="HUNT_XP",observed=520,nativeProfileSha=H(800),playerFileSha=H(801))
    er,et=wrap(EARNED,ep,K(191));put(profile_path,PROFILE_FILE,dict(kind="earned",raw=er.hex(),tag=et));self.assertEqual(actual._profile(U(1),520)[2],"earned");self.assertEqual(auth(*gate.issue(er,et,"earned",520),K(192),GATE)["realm"],"Articuno")
    bad,bt=wrap(EARNED,dict(ep,realm="articuno"),K(191));put(profile_path,PROFILE_FILE,dict(kind="earned",raw=bad.hex(),tag=bt))
    with self.assertRaises(ValueError):actual._profile(U(1),520)
    with self.assertRaises(ValueError):gate.issue(bad,bt,"earned",520)
    profile_path.write_bytes(origin_bytes)
    def clock_observation(boot,t,cb):
     r,k=wrap(CLOCK,dict(scope=ledger.scope,boot=boot,tick=t,callbackTick=cb),K(194));put(clockdir/'current.clock',CLOCK_FILE,dict(raw=r.hex(),tag=k))
    clock_observation(X(998),520,10)
    with self.assertRaises(ValueError):loop.control_step()
    clock_observation(X(999),520,10);self.assertEqual(loop.control_step(),3);self.assertIsNone(loop.control_step())
    br,bt=wrap(BOOTSTRAP,dict(scope=ledger.scope,boot=X(999),tick=521,callbackTick=11),K(194));put(clockdir/'current.clock',CLOCK_FILE,dict(raw=br.hex(),tag=bt))
    with self.assertRaises(ValueError):loop.control_step()
    clock_observation(X(999),520,10)

    import os
    fixture=os.environ.get("ORIGINS_CAPTURE_CONTROL_FIXTURE")
    if fixture:Path(fixture).write_bytes((control/"current.bundle").read_bytes())
    import os,time
    os.utime(clockdir/'current.clock',ns=(time.time_ns()-20_000_000_000,time.time_ns()-20_000_000_000))
    with self.assertRaises(ValueError):loop.control_step()
    clock_observation(X(999),520,10)
    bad=snapdir/(U(1)+'.snapshot');saved=bad.read_bytes();bad.chmod(0o644)
    with self.assertRaises(ValueError):actual.snapshot(U(1))
    bad.chmod(0o600);bad.write_bytes(saved.replace(b'"raw":"',b'"raw":"00',1))
    with self.assertRaises(ValueError):actual.snapshot(U(1))
    bad.write_bytes(saved)
   request=dict(scope=ledger.scope,slot=slot,generation=1,actor=X(1),session=X(3),request=X(202),selected=0,ballCount=4,unitFingerprint=stock.MODE_UNIT,ballItem=stock.BALL,observed=520,profileProofSha=H(800),authProofSha=H(801),regionalProofSha=H(802),characterLevel=3,regionalMilestoneLevel=10)
   if worker_host:request.update(authProofSha=g['authProofSha'],regionalProofSha=g['regionalProofSha'],regionalMilestoneLevel=g['regionalMilestoneLevel'])
   req,reqTag=wrap(PLAYER_REQUEST,request,K(185));ack=receipt('REQUEST',req,reqTag,520);self.assertEqual(auth(*ack,keys['witness'],TRANSPORT_ACK)['state'],'reserved-stock')
   pb=json.loads(j.db.execute('SELECT plan FROM corrected_capture_request WHERE request=?',(X(202),)).fetchone()[0]);pb.pop('schema');p=stock.Plan(**pb);_,o=ledger._row(p);k=requests.plan_tag(p)
   rr,rt=ledger.reservation_wire(p);paid=stock.auth(rr,rt,sk['ball'],stock.RESERVATION)
   v=dict(scope=ledger.scope,slot=slot,generation=1,entity=X(500),pokemon=X(501),ballReservation=paid['ballReservation'],paidBallProofSha=paid['paidBallProofSha'],unitFingerprint=paid['unitFingerprint'],ballItem=paid['ballItem'],species=site['species'],family=site['family'],realm=site['realm'],level=site['level'],region=site['region'],witness=site['witness'],mode=CAPTURE,retentionProofSha=site['nativeGuardProof'],observed=520,dayTime=14000,actor=X(1),session=X(3),characterLevel=3,regionalMilestoneLevel=10,profileProofSha=H(800),authProofSha=H(801),regionalProofSha=H(802))
   if worker_host:
    v.update(authProofSha=g['authProofSha'],regionalProofSha=g['regionalProofSha'],regionalMilestoneLevel=g['regionalMilestoneLevel']);observation(520,'RESERVED',p)
   raw,tag=wrap(PREPARED,v,keys['prepared']);ps=digest(raw);ack=receipt('PREPARED',raw,tag,520);self.assertEqual(auth(*ack,keys['witness'],TRANSPORT_ACK)['state'],'inserting');self.assertEqual(ack,receipt('PREPARED',raw,tag,520))
   with self.assertRaises(ValueError),j.txn():physical.reserve_locked(ORDINARY,slot,1,X(600),X(601),H(800),521)
   permitRaw,permitTag=transport.schedule_insertion(slot,1,ps,520,lead=2) # exact retained planned attempt
   self.assertEqual(auth(permitRaw,permitTag,keys['witness'],INSERTION)['insertTick'],522)
   self.assertTrue(capture.prepared_exact(slot,1,ps,522));self.assertFalse(capture.prepared_exact(slot,1,ps,523))
   frame=auth(*transport.control(521),keys['witness'],TRANSPORT_CONTROL);self.assertEqual(next(z for z in frame['rows'] if z['slot']==slot)['insertion']['raw'],permitRaw.hex())
   with self.assertRaises(ValueError):capture.insertion_permit(slot,1,ps,523,host,521)
   b={x:v[x] for x in BASE};b.update(observed=523,preparedSha=ps,insertedTick=522,insertionProofSha=digest(canonical(['ORIGINS-CORRECTED-ACTUAL-ENTITY-LOAD-LATER-STOCK-TICK-V1',ps,522,523,v['entity'],v['pokemon']])))
   if worker_host:observation(523,'RESERVED',p)
   raw,tag=wrap(GEN,b,keys['generation']);ack=receipt('BOUND',raw,tag,523);self.assertEqual(auth(*ack,keys['witness'],TRANSPORT_ACK)['state'],'seated');seatraw,seattag=capture.seat_wire(slot,1,523);seat=auth(seatraw,seattag,keys['witness'],WITNESS)
   host.retained_capture_stock_plan_tag=lambda plan:k if plan==p else b''
   if worker_host:observation(524,'RESERVED',p)
   start=transport.start_throw(slot,1,524);self.assertEqual(json.loads(start.payload)['phase'],'STARTED');
   if worker_host:
    with self.assertRaises(ValueError):transport.confirm_throw(slot,1,524)
    observation(524,'STARTED',p)
   ready=transport.confirm_throw(slot,1,524);self.assertEqual(auth(*ready,keys['witness'],THROW_READY)['plan'],p.body())
   if worker_host:
    clock_observation(X(999),524,11);loop.control_step();action_file=(control/'current.bundle').read_bytes();action_env=json.loads(action_file)[1];action_raw=bytes.fromhex(action_env['raw']);self.assertEqual(hmac.digest(keys['witness'],action_raw,'sha256').hex(),action_env['tag'])
    action_body=json.loads(action_raw)[1];projection=next(x['wire'] for x in action_body['actions'] if x['kind']=='WRITE_PROJECTION');projection_raw=bytes.fromhex(projection['raw'])
    self.assertEqual(auth(projection_raw,projection['tag'],K(199),__import__('corrected_capture_worker').WRITE_PROJECTION)['plan'],p.body())
    with self.assertRaises(ValueError):auth(projection_raw,projection['tag'],keys['witness'],__import__('corrected_capture_worker').WRITE_PROJECTION)
    fixture=os.environ.get('ORIGINS_CAPTURE_ACTION_FIXTURE')
    if fixture:Path(fixture).write_bytes(action_file)
   dr,dt=stock.sign(DEBIT,dict(seat,projectile=X(502),throwTick=525,selected=0,beforeCount=4,afterCount=3),sk['debit']);receipt('DEBIT',dr,dt,525)
   terminalTick=530;flushTick=533;reviewTick=534
   if missed:
    drop=dict(seat,species=v['species'],family=v['family'],realm=v['realm'],level=v['level'],region=v['region'],populationWitness=v['witness'],projectile=X(502),returnedItemEntity=X(503),paidDebitProofSha=digest(dr),throwTick=525,dropTick=530,observed=531,selected=0,receivedSlot=0,modeBefore=H(980),modeAfter=H(981),outcome='NATIVE_MISSED_RETURN_AVAILABLE')
    dropr,dropt=wrap(DROP,drop,K(188))
    with self.assertRaises(ValueError):receipt('DROP_OFFER',dropr,dropt,531)
    if worker_host:
     r,_=ledger._row(p);fields=ledger.fields(p,o,r,526);sr,st=stock.sign(stock.NATIVE,dict(fields,nativeFileSha=H(1000+p.revision)),sk['native']);host.state=o.after;observation(526,'CLAIMED',p)
     proof=stockdir/(digest(('origins-corrected-stock-proof/'+p.nonce).encode())+'.receipt');put(proof,STOCK_FILE,dict(returned=False,raw=sr.hex(),tag=st.hex()));self.assertEqual(json.loads(transport.recover_throw(slot,1,526).payload)['phase'],'SETTLED')
     observation(531)
    else:finish(p,o,k,524,started=True)
    receipt('DROP_OFFER',dropr,dropt,531)
    reserved,rt=return_offers.pending_acks(531)[0];rr=auth(reserved,rt,keys['witness'],RETURN_ACK);pb=dict(rr['plan']);pb.pop('schema');return_plan=stock.Plan(**pb)
    startTick=532
    if expired:
     old=return_plan
     if worker_host:
      observation(532,'RESERVED',old);actual.current_capture_worker_stage(auth(native_stage,nt,K(180),STAGE),612)
      with self.assertRaises(ValueError):return_offers.cancel_expired(slot,1,612)
      expiry_path=expirydir/(digest(('origins-corrected-return-expiry/'+old.nonce).encode())+'.receipt')
      def expired_proof(boot):
       r,t=wrap(EXPIRY,dict(scope=ledger.scope,boot=boot,plan=old.body(),observed=612,kind='EXACT_RETAINED_RESERVED_NEVER_DISPATCHED'),K(195));put(expiry_path,EXPIRY_FILE,dict(raw=r.hex(),tag=t))
      expired_proof(X(998));self.assertFalse(actual.no_native_dispatch(old));expired_proof(X(999));self.assertTrue(actual.no_native_dispatch(old))
      clock_observation(X(999),612,102);loop.control_step()
      ex=shared.release_permit(old);self.assertIsNotNone(ex)
      from corrected_capture_worker_bundle import BUNDLE
      w=json.loads((control/'current.bundle').read_bytes())[1];payload=auth(bytes.fromhex(w['raw']),w['tag'],keys['witness'],BUNDLE)
      self.assertEqual(sum(a['kind']=='RETURN_EXPIRED' for a in payload['actions']),1);observation(612)
     else:ex=return_offers.cancel_expired(slot,1,612)
     self.assertEqual(json.loads(ex.payload)['phase'],'EXPIRED');self.assertEqual(host.state.credits,(0,0,0,3));self.assertEqual(return_offers.expired_ack(old.nonce,612),ex)
     drop['observed']=612;dropr,dropt=wrap(DROP,drop,K(188));receipt('DROP_OFFER',dropr,dropt,612)
     reserved,rt=return_offers.pending_acks(612)[0];rr=auth(reserved,rt,keys['witness'],RETURN_ACK);pb=dict(rr['plan']);pb.pop('schema');return_plan=stock.Plan(**pb);self.assertNotEqual(old.nonce,return_plan.nonce);startTick=613
    hst=actual if worker_host else host
    if worker_host:observation(startTick,'RESERVED',return_plan)
    self.assertEqual(json.loads(return_offers.start(slot,1,startTick,hst).payload)['phase'],'STARTED')
    if worker_host:observation(startTick,'STARTED',return_plan)
    ready=auth(*return_offers.confirm(slot,1,hst,startTick),keys['witness'],RETURN_READY);self.assertEqual(ready['receivedSlot'],0)
    mr={k:drop[k] for k in SEAT|{'species','family','realm','level','region','populationWitness','projectile','returnedItemEntity','paidDebitProofSha','throwTick','dropTick','selected','receivedSlot'}}
    mr.update(pickupTick=startTick+1,beforeInventory=drop['modeBefore'],afterInventory=drop['modeAfter'],outcome='MISSED_NATIVE_RETURN_PICKUP');mraw,mt=wrap(MISS,mr,keys['miss'])
    row,ro,_=returns.row(return_plan);host.state=ro.after
    save=returns.save_fields(return_plan,ro,digest(mraw),startTick+1,startTick+2);host.return_wire=stock.sign(RETURN_SAVE,dict(save,nativeFileSha=H(1200)),K(187))
    if worker_host:
     sr,st=host.return_wire;observation(startTick+2,'CLAIMED',return_plan);proof=stockdir/(digest(('origins-corrected-stock-proof/'+return_plan.nonce).encode())+'.receipt');put(proof,STOCK_FILE,dict(returned=True,raw=sr.hex(),tag=st.hex()))
    receipt('MISS',mraw,mt,startTick+2)
    if worker_host:observation(startTick+3)
    pr,pt=capture.miss_permit(slot,1,return_plan,startTick+2);pv=auth(pr,pt,keys['permit'],MREMOVE)
    terminalSerial=pv['terminalSerial'];terminalTick=startTick+1;flushTick=startTick+4;reviewTick=startTick+5
    removed={k:seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session')};removed.update(schema=MREMOVED,terminalSerial=terminalSerial,observedTick=startTick+3,removed='ORIGINAL_DISCARDED',noOwnedReadbackSha=digest(canonical(['ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-REMOVAL-NATIVE-READBACK-V1',seat,terminalSerial,startTick+3,'PARTY_PC_BACKUP_ABSENT','ORIGINAL_DISCARDED','LOADED_ALIAS_ABSENT'])))
    raw=canonical(removed);receipt('REMOVAL',raw,hmac.digest(keys['removal'],raw,'sha256'),startTick+3)
   else:
    evidence=dict(seat,species=v['species'],family=v['family'],realm=v['realm'],level=v['level'],region=v['region'],populationWitness=v['witness'],projectile=X(502),paidDebitProofSha=digest(dr),throwTick=525,hitTick=526,eventTick=530,outcome='CAPTURED' if success else 'FAILED_ROLL',location='PARTY' if success else 'WILD_RELEASED')
    tr=canonical([OUTCOME,'EXACT_NATIVE_CAPTURE_TERMINAL' if success else 'EXACT_NATIVE_CAPTURE_FAILED',ledger.scope,evidence]);tt=hmac.digest(keys['outcome'],tr,'sha256').hex()
    with self.assertRaises(ValueError):receipt('TERMINAL',tr,tt,530)
    if worker_host:
     r,_=ledger._row(p);fields=ledger.fields(p,o,r,526);sr,st=stock.sign(stock.NATIVE,dict(fields,nativeFileSha=H(1000+p.revision)),sk['native']);host.state=o.after;observation(526,'CLAIMED',p)
     proof=stockdir/(digest(('origins-corrected-stock-proof/'+p.nonce).encode())+'.receipt');put(proof,STOCK_FILE,dict(returned=False,raw=sr.hex(),tag=st.hex()))
     self.assertEqual(json.loads(transport.recover_throw(slot,1,526).payload)['phase'],'SETTLED');self.assertEqual(shared.release_permit(p),transport.recover_throw(slot,1,526));observation(527)
    else:finish(p,o,k,524,started=True)
    ack=receipt('TERMINAL',tr,tt,530);self.assertEqual(auth(*ack,keys['witness'],TRANSPORT_ACK)['state'],'terminal')
    if not success:
     pr,pt=capture.failure_permit(slot,1,531);pv=auth(pr,pt,keys['permit'],FREMOVE)
     removed={k:seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session')};removed.update(schema=FREMOVED,terminalSerial=pv['terminalSerial'],observedTick=532,removed='ORIGINAL_DISCARDED',noOwnedReadbackSha=digest(canonical(['ORIGINS-STAGE33-CORRECTED-CAPTURE-REMOVAL-NATIVE-READBACK-V1',seat,pv['terminalSerial'],532,'PARTY_PC_BACKUP_ABSENT','ORIGINAL_DISCARDED','LOADED_ALIAS_ABSENT'])))
     raw=canonical(removed);receipt('REMOVAL',raw,hmac.digest(keys['removal'],raw,'sha256').hex(),532)
    terminalSerial=digest(tr)
   fv={k:seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session','ballReservation')};fv.update(terminalSerial=terminalSerial,terminalTick=terminalTick,reason='NATIVE_CAPTURE_MISSED_RETURN' if missed else ('NATIVE_CAPTURE' if success else 'NATIVE_CAPTURE_FAILED'),flushTick=flushTick,boot=X(999))
   fr,ft=wrap(FLUSH,fv,keys['flush']);receipt('FLUSH',fr,ft,flushTick)
   live=d/'native';live.mkdir(mode=0o700);(live/'entities').mkdir()
   (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',flushTick)))))
   ep=live/'entities/r.0.0.mca';ep.write_bytes(region([ordinary(UUID(int=9999))]))
   bare=member(specimen=UUID(int=501),species=v['species'],trainer=UUID(int=1)).replace(nfield('Level',3,num(2)),nfield('Level',3,num(v['level'])))
   marked=bare[:-1]+nfield('PersistentData',10,ncompound(nfield(MARKER,10,ncompound(*(nfield(k,8,nstring(value)) for k,value in marker_fields(v,ps).items())))))+b'\0'
   native_party=party(nfield('Slot0',10,marked)) if success else party()
   clear_party=party(nfield('Slot0',10,bare))
   for kind,data in (('playerpartystore',native_party),('pcstore',pc())):
    path=live/'pokemon'/kind/U(1)[:2]/(U(1)+'.dat');path.parent.mkdir(parents=True);path.write_bytes(data)
    if success:
     sv={k:seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session')};sv.update(schema=STORE,terminalSerial=digest(tr),terminalTick=530,queuedTick=531,location='PARTY',store='PARTY' if kind=='playerpartystore' else 'PC',presence='PRESENT' if kind=='playerpartystore' else 'ABSENT',serializedPrimarySha=digest(data));sr=canonical(sv);receipt('STORE',sr,hmac.digest(keys['store'],sr,'sha256'),532)
   st=live.stat();stageRaw,stageTag=wrap(STAGE,dict(scope=ledger.scope,boot=X(999),policySha=POLICY_PIN,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=532,expiresTick=max(550,reviewTick+20),nativeInstallationProofSha=H(999)),K(180))
   snap=worker.export(live,d/'export',fr,ft,stageRaw,stageTag,reviewTick)
   view=worker.review(snap,reviewTick);self.assertEqual(view['terminalSerial'],terminalSerial)
   saved=snap.root/'entities/r.0.0.mca';before=saved.read_bytes();saved.write_bytes(region([ordinary(UUID(int=500))]))
   with self.assertRaises(ValueError):worker.review(snap,reviewTick)
   saved.write_bytes(before)
   ep.write_bytes(region([ordinary(UUID(int=500))]))
   bad=worker.export(live,d/'aliased',fr,ft,stageRaw,stageTag,reviewTick)
   with self.assertRaises(ValueError):worker.review(bad,reviewTick)
   if scheduler:
    from corrected_capture_actor_gate import Authority as GateAuthority
    from corrected_capture_worker_bundle import Bundle,WIRE,BUNDLE
    from corrected_capture_artifact_scheduler import ArtifactScheduler
    control=d/'control';control.mkdir(mode=0o700);exports=d/'exports';exports.mkdir(mode=0o700)
    host.current_capture_worker_stage=lambda v,t:v==auth(stageRaw,stageTag,K(180),STAGE) and 532<=t<=550
    host.current_native_profile_wires=lambda t:()
    host.current_native_custody_session=lambda *a:None
    gate=GateAuthority(capture,K(190),K(191),K(192),explicit=True)
    bundle=Bundle(transport,worker,control,gate,explicit=True);sch=ArtifactScheduler(bundle,live,exports,explicit=True);ep.write_bytes(before)
    got=sch.step(stageRaw,stageTag,reviewTick);self.assertEqual(len(got),1);self.assertEqual(got[0][:2],(slot,1));self.assertEqual(sch.step(stageRaw,stageTag,reviewTick),())
   else:worker.retire(snap,reviewTick)
   if success:
    self.assertTrue(capture.pending_owned(X(501),534))
    permit,pt=custody.permit(slot,1,X(3),X(910),host,535);q=auth(permit,pt,K(182),CLEAR_PERMIT)
    self.assertFalse(q['recoverAbsent'])
    for kind,data in (('PARTY',clear_party),('PC',pc())):
     s=dict(schema=CLEAR_STORE,scope=ledger.scope,slot=slot,generation=1,actor=X(1),entity=X(500),pokemon=X(501),session=X(3),nonce=X(910),permitSha=digest(permit),clearTick=536,location='PARTY',store=kind,presence='PRESENT_CLEARED' if kind=='PARTY' else 'ABSENT',serializedPrimarySha=digest(data));raw=canonical(s);receipt('CUSTODY_CLEAR_STORE',raw,hmac.digest(K(183),raw,'sha256'),537)
    ep.write_bytes(before)
    with self.assertRaises(ValueError):custody.complete(slot,1,live,d/'still-marked',stageRaw,stageTag,537)
    self.assertTrue(capture.pending_owned(X(501),537))
    (live/'pokemon/playerpartystore'/U(1)[:2]/(U(1)+'.dat')).write_bytes(clear_party)
    if scheduler:
     done=sch.clear_step(stageRaw,stageTag,537);self.assertEqual(len(done),1);self.assertEqual(done[0][:2],(slot,1));self.assertEqual(sch.clear_step(stageRaw,stageTag,537),())
     row=j.db.execute('SELECT saved,saved_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?',(slot,1)).fetchone()
     from corrected_capture_custody_clear import CLEAR_SAVED
     clearance=auth(*row,K(184),CLEAR_SAVED)
     bundle.step(stageRaw,stageTag,538);w=json.loads((control/'current.bundle').read_bytes());self.assertEqual(w[0],WIRE)
     value=auth(bytes.fromhex(w[1]['raw']),w[1]['tag'],keys['witness'],BUNDLE);acks=[a for a in value['actions'] if a['kind']=='CUSTODY_ACK'];self.assertEqual(len(acks),1)
     self.assertEqual(auth(bytes.fromhex(acks[0]['wire']['raw']),acks[0]['wire']['tag'],K(184),CLEAR_ACK)['nonce'],X(910))
    else:clearance=custody.complete(slot,1,live,d/'clear-export',stageRaw,stageTag,537)
    self.assertEqual(clearance['outcome'],'ACTUAL_MARKER_FREE_NATIVE_OWNED_DURABLE');self.assertFalse(capture.pending_owned(X(501),537));self.assertEqual(auth(*custody.ack(slot,1,538),K(184),CLEAR_ACK)['nonce'],X(910))
   with j.txn():self.assertEqual(physical.latest_locked(slot)['state'],'retired')
   self.assertEqual(host.state.credits,(0,0,0,4 if missed else 3));j.close();ledger.close();shared.close()
   if worker_host:
    for x in empty:x.db.close()
if __name__=='__main__':unittest.main()
