"""Exact independent Fishing global physical extension, detached signed fixtures.
Real selected+common SQLite stores, actual 49-guard Woodland source. No native
gameplay, packet authorization, or fabricated active deployment.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest,os,hmac,json
import corrected_fishing_physical_fence as x
import corrected_fishing_paid as fishing
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,DOMAIN as OWNER_DOMAIN,Plan,canonical as owner_canonical
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as BASE_APPROVAL,MODES,ORDINARY,CAPTURE,POLICY as BASE_PHYSICAL
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,PERMIT,ADMISSION,PARTS,GEOS,PAIR,SOLO,POLICY as GUARDIAN_POLICY,GEOMETRY as GUARDIAN_BASIS,PACKSET
from native_stage33_scheduler import canonical,digest
from test_corrected_fishing_paid import Host,FH,U
from dataclasses import asdict,replace
def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sha(i):return f'{i:064x}'
def sign(d,v,k):raw=canonical([d,v]);return raw,hmac.digest(k,raw,'sha256').hex()
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=TemporaryDirectory();self.path=Path(self.tmp.name);self.now=2**34
  self.owner,self.session=U(1),U(2);self.world,self.deployment=U(91),U(90)
  b=fishing.Book(fishing.STAGE,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes())
  self.book=b;self.hs=Host();self.fh=FH();self.common_keys={k:key(i+1) for i,k in enumerate(sorted(LANES))}
  self.common=CorrectedOwnerFenceJournal(self.path/'common.sqlite',self.world,self.deployment,fishing.STAGE,fishing.GEOMETRY,PACKSET,self.common_keys,key(126),self.fh)
  self.native=tuple(key(k) for k in range(121,126));self.paid=fishing.Journal(self.path/'paid.sqlite',b,self.common,*self.native,create=True);self.fh.ledger=self.paid
  cells=[None]*41;cells[7]=fishing.Cell('a'*64,1,None,None);self.hs.b=fishing.Snapshot(self.owner,self.world,self.session,0,None,7,tuple(cells),fishing.Progress());self.paid.enroll(self.hs,self.owner)
  self.scope=dict(deployment=uid(90),world=uid(91),archive=fishing.GEOMETRY,stage=fishing.STAGE,packset=PACKSET,policy=GUARDIAN_POLICY,geometryBasis=GUARDIAN_BASIS,pairSelection=PAIR,soloSelection=SOLO)
  self.gkeys={k:key(i+101) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
  self.depauth=sign(DEPLOYMENT,dict(scope=self.scope,keys={k:digest(v) for k,v in self.gkeys.items()},issued=self.now,expires=self.now+100000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=sha(1),rawWitnessRetentionSha=sha(2),puzzleInstallationSha=sha(3),nativeHostProofSha=sha(4)),key(110))
  self.baseauth=sign(BASE_APPROVAL,dict(scope=self.scope,policySha=BASE_PHYSICAL,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(112)),modes=sorted(MODES),issued=self.now,expires=self.now+99999),key(111))
  self.open_selected(self.now)
  self.extdoc=dict(scope=self.scope,basePolicy=BASE_PHYSICAL,baseApproval=self.physical.approvalPin,source=fishing.PHYSICAL,site=x.SITE,mode=x.MODE,root=x.ROOT,species=x.SPECIES,level=3,cooldown=x.COOLDOWN,review=x.MODES_ONLY,extensionKey=digest(key(114)),actorKey=digest(key(115)),preparedKey=digest(key(116)),terminalKey=digest(key(117)),nativeKeys=[digest(k) for k in self.native],issued=self.now,expires=self.now+99998)
  self.extauth=sign(x.APPROVAL,self.extdoc,key(113));self.open_ext(self.now)
 def open_selected(self,tick):
  self.j=SelectedJournal(self.path/'selected.sqlite',*self.depauth,key(110),self.gkeys,tick,explicit=True);self.physical=CorrectedPhysicalModeFence(self.j,*self.baseauth,key(111),key(112),tick,explicit=True)
 def open_ext(self,tick):self.ext=x.CorrectedFishingPhysicalFence(self.physical,self.paid,*self.extauth,key(113),key(114),key(115),key(116),key(117),tick,explicit=True)
 def tearDown(self):self.j.close();self.paid.close();self.common.close();self.tmp.cleanup()
 def plan(self,tick,i,revision):
  r=fishing.Ready(self.owner,self.world,self.deployment,self.session,U(i),U(i+1),tick,1000+i,'a'*64,sha(9),sha(10));rw=x.sign_native(fishing.READY,r.fields(),self.native[0]);o=fishing.order(self.book,r,self.hs.b,rw,self.native[0]);p=Plan(fishing.STAGE,fishing.GEOMETRY,PACKSET,self.world,self.deployment,self.owner,self.session,r.nonce,'FISHING',revision,tick,tick+60,fishing.h(owner_canonical(asdict(o))));self.paid.prepare(self.hs,r,p,rw);tag=hmac.digest(self.common_keys['FISHING'],OWNER_DOMAIN+b'PLAN\0'+owner_canonical(p.body()),'sha256');self.common.reserve(p,tag,tick);return p,o,tag
 def actor(self,o,bank=x.BANKS[0],left=40):return x.sign_native(x.ACTOR,x.actor_fields(o,bank,left),key(115))
 def prepared(self,p,o,v,e,b,tick):
  return x.sign_native(x.PREPARED,x.prepared_fields(o,p,v['actorSha'],U(e),U(b),tick,o.ready.callback_tick+tick-o.ready.world_tick),key(116))
 def guardian(self,actor,session,lead,tick,offset,site='reedglass',realm='zapdos'):
  roster=[dict(actor=actor,session=session,lead=lead,realm=realm,level=10,root='F003',species='cobblemon:magikarp',className='Warrior',profileProofSha=sha(12))]
  p=dict(scope=self.scope,run=uid(offset),site=site,mode='solo',nonce=uid(offset+1),seats=[[actor,session,lead]],issued=tick,expires=tick+100)
  pr,pt=sign(PERMIT,p,self.gkeys['permit']);a=dict(scope=self.scope,run=p['run'],site=p['site'],mode=p['mode'],nonce=p['nonce'],roster=roster,observed=tick,surveyProofSha=sha(13),nativeAuthProofSha=sha(14),currentPuzzleProofSha=sha(15));ar,at=sign(ADMISSION,a,self.gkeys['admission']);self.j.admit(pr,pt,ar,at,tick,physical=self.physical);return p,pr
 def test_cross_mode_actor_specimen_collision_and_unstarted_expiry(self):
  t=self.now+10;p,o,tag=self.plan(t,10,1);a,b,c=sorted(self.physical.sites)[:3]
  with self.j.txn():
   self.physical.reserve_locked(ORDINARY,a,1,uid(30),uid(31),sha(20),t);self.physical.claim_seat_locked(ORDINARY,a,1,uid(1),uid(40),uid(41))
   self.physical.reserve_locked(CAPTURE,b,1,uid(32),uid(33),sha(21),t)
  with self.assertRaises(ValueError):self.ext.reserve(p,self.actor(o),t)
  with self.j.txn():self.physical.release_seat_locked(ORDINARY,a,1,uid(1),uid(40),uid(41))
  bad=x.actor_fields(o,x.BANKS[0],40);bad['selected']=1
  with self.assertRaises(ValueError):self.ext.reserve(p,x.sign_native(x.ACTOR,bad,key(115)),t)
  bad=x.actor_fields(o,x.BANKS[0],40);bad['bank']=[-1288,105,-441]
  with self.assertRaises(ValueError):self.ext.reserve(p,x.sign_native(x.ACTOR,bad,key(115)),t)
  guard,_=self.guardian(uid(42),uid(43),uid(44),t,500,site='moraine',realm='articuno')
  v=self.ext.reserve(p,self.actor(o),t);g=v['generation'];self.assertEqual(g,1)
  with self.j.txn():
   self.assertEqual(self.physical.active_refs_locked(),{uid(1),uid(2)})
   self.assertEqual(self.physical.identity_locked(uid(10))['mode'],x.MODE)
  with self.assertRaises(ValueError),self.j.txn():self.physical.claim_seat_locked(CAPTURE,b,1,uid(2),uid(50))
  with self.assertRaises(ValueError):self.guardian(uid(1),uid(47),uid(48),t+1,600)
  with self.assertRaises(ValueError):self.guardian(uid(10),uid(47),uid(48),t+1,600)
  with self.assertRaises(ValueError):self.guardian(uid(45),uid(47),uid(48),t+1,10)
  for collision in (30,41,42,500):
   with self.assertRaises(ValueError):self.ext.prepared(g,p,self.prepared(p,o,v,collision,61,t+1),t+1)
  with self.j.txn():self.assertIsNone(self.physical.identity_locked(uid(61)))
  v=self.ext.prepared(g,p,self.prepared(p,o,v,60,61,t+1),t+1)
  with self.assertRaises(ValueError):self.ext.schedule(g,p,t+1,t+4)
  with self.assertRaises(ValueError),self.j.txn():self.physical.reference_locked((uid(60),))
  with self.assertRaises(ValueError):self.ext.expire(g,p,t+61)
  self.assertTrue(self.common.expire(p,t+61));self.paid.expire_unstarted(p);v=self.ext.expire(g,p,t+61);self.assertEqual(v['phase'],'RETIRED')
  self.j.close();self.open_selected(t+62);self.open_ext(t+62);self.assertEqual(self.ext.retained(g,p,t+62),v)
  with self.j.txn():
   self.assertEqual(self.physical.active_refs_locked(),set());self.assertEqual(self.physical.identity_locked(uid(61))['kind'],'pokemon')
   self.assertEqual(self.physical.approvalPin,self.extdoc['baseApproval'])
  with self.assertRaises(ValueError),self.j.txn():self.physical.reserve_locked(CAPTURE,c,1,uid(61),uid(70),sha(50),t+62)
  # Guardian may now use original actor, never aliases of retired Fishing specimen.
  good,raw=self.guardian(uid(1),uid(47),uid(48),t+62,600)
  q=dict(scope=self.scope,run=good['run'],site=good['site'],mode=good['mode'],nonce=good['nonce'],permitSha=digest(raw),selection=SOLO,geometry=GEOS['reed-solo'],specimens=[[uid(61),uid(71)]],prepared=t+63,observed=t+63)
  with self.assertRaises(ValueError):self.j.prepared(*sign(PARTS['prepared'],q,self.gkeys['spawn']),t+63,physical=self.physical)
 def test_native_due_bound_paid_then_actual_terminal_cooldown(self):
  from corrected_fishing_spot_cue import frame,DOMAIN
  cue_frames=[]
  def cue(now,phase,available):
   raw,tag=frame(self.ext,sha(99),U(777),now,key(118));q=json.loads(raw);self.assertEqual((q['phase'],q['available']),(phase,available));self.assertEqual(hmac.digest(key(118),(DOMAIN+'\0').encode()+raw,'sha256'),tag);cue_frames.append(dict(raw=raw.hex(),tag=tag.hex()));return q
  cue(self.now,'FRESH',True)
  with self.assertRaises(ValueError):frame(self.ext,sha(99),U(777),self.now,key(114))
  t=self.now+20;p,o,tag=self.plan(t,10,1);v=self.ext.reserve(p,self.actor(o,left=20),t);g=v['generation'];v=self.ext.prepared(g,p,self.prepared(p,o,v,60,61,t+1),t+1)
  self.common.start(p,tag,t+2);self.paid.start(self.hs,p)
  with self.assertRaises(ValueError):self.ext.schedule(g,p,t+2,t+21)
  due=t+5;auth,mac=self.ext.schedule(g,p,t+2,due);self.assertTrue(auth and mac)
  with self.assertRaises(ValueError):self.ext.schedule(g,p,t+3,t+6)
  r=o.ready;sp=fishing.Spawn(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,o.ready_sha,r.lease_sha,U(60),U(61),due,r.callback_tick+5,True,True);sw=x.sign_native(fishing.SPAWN,sp.fields(),self.native[1]);es=fishing.EntitySave(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,sp.entity,sp.pokemon,fishing.h(sw.raw),due+1,sha(21),sha(22),True);ew=x.sign_native(fishing.ENTITY,es.fields(),self.native[2])
  wrong=replace(sp,world_tick=due+1,callback_tick=r.callback_tick+6);w=x.sign_native(fishing.SPAWN,wrong.fields(),self.native[1]);wrong_es=replace(es,spawn_sha=fishing.h(w.raw));e=x.sign_native(fishing.ENTITY,wrong_es.fields(),self.native[2])
  with self.assertRaises(ValueError):self.ext.spawned(g,p,wrong,w,wrong_es,e,due+2)
  v=self.ext.spawned(g,p,sp,sw,es,ew,due+1);self.assertEqual(v['phase'],'SPAWNED')
  with self.assertRaises(ValueError):self.ext.release_paid(g,p,due+1)
  t0=self.paid.attach(self.hs,p,sp,es,sw,ew);self.hs.b=t0.after;self.hs.tick=due+2;m=fishing.fields(t0,p,self.hs.tick);m['nativeFileSha']=sha(25);self.hs.wire=x.sign_native(fishing.WIRE,m,self.native[4]);value=self.paid.recover(self.hs,p)
  settle=hmac.digest(self.common_keys['FISHING'],OWNER_DOMAIN+b'SETTLE\0'+owner_canonical(value.body()),'sha256');self.common.settle(value,settle);v=self.ext.release_paid(g,p,due+2);self.assertEqual(v['phase'],'ACTIVE')
  self.assertEqual(self.paid.level(self.owner),(8,1,1));cue(due+2,'ACTIVE',False)
  with self.j.txn():self.assertEqual(self.physical.active_refs_locked(),set())
  term=dict(schema=x.TERMINAL,**x.native_identity(r),generation=g,entity=sp.entity,pokemon=sp.pokemon,spawn_sha=v['spawnSha'],entity_proof_sha=v['entityProofSha'],observed=due+10,flush_tick=due+11,entity_file_sha=sha(50),removal_reason='KILLED',actual_terminal=True,explicit_flush=True,durable_absence=True)
  bad=dict(term,durable_absence=False)
  with self.assertRaises(ValueError):self.ext.terminal(g,p,x.sign_native(x.TERMINAL,bad,key(117)),due+11)
  v=self.ext.terminal(g,p,x.sign_native(x.TERMINAL,term,key(117)),due+11);self.assertEqual(v['readyAt'],due+11+600)
  with self.j.txn():self.assertEqual(self.physical.identity_locked(uid(61))['mode'],x.MODE)
  self.assertEqual(cue(v['readyAt']-1,'RETIRED',False)['nextDue'],v['readyAt']);cue(v['readyAt'],'RETIRED',True)
  out=os.getenv('ORIGINS_CORRECTED_FISHING_CUE_CASE');
  if out:Path(out).write_text(json.dumps(cue_frames,separators=(',',':')))
  t=v['readyAt'];p2,o2,tag2=self.plan(t,80,2);self.assertEqual(self.ext.reserve(p2,self.actor(o2),t)['generation'],2)
  # Database loss is an explicit hold rather than a new free Fishing site.
  row=self.j.db.execute('SELECT * FROM corrected_fishing_generation WHERE generation=2').fetchone();self.j.db.execute('DELETE FROM corrected_fishing_generation WHERE generation=2')
  with self.assertRaises(ValueError):self.ext.retained(2,p2,t)
  self.j.db.execute('INSERT INTO corrected_fishing_generation VALUES(?,?,?,?,?)',row)
  burn=self.j.db.execute('SELECT * FROM corrected_physical_identity WHERE id=?',(uid(60),)).fetchone();self.j.db.execute('DELETE FROM corrected_physical_identity WHERE id=?',(uid(60),))
  with self.assertRaises(ValueError):self.ext.retained(2,p2,t)
  self.j.db.execute('INSERT INTO corrected_physical_identity VALUES(?,?,?,?,?,?,?)',burn);self.assertEqual(self.ext.retained(2,p2,t)['phase'],'RESERVED')
 def test_live_worker_original_cast_native_ready_and_paid_terminal(self):
  from corrected_fishing_runtime_worker import CorrectedFishingRuntimeWorker,REQUEST,ACK,LEASE,sign as live_sign,parse as live_parse
  from corrected_profession_worker import plan_doc
  from stage33_cook_paid import fingerprint
  rod=fingerprint('{count:1,id:"minecraft:fishing_rod"}');other=fishing.Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);cells=[other]*41;cells[7]=fishing.Cell(rod,1,None,None);self.hs.b=replace(self.hs.b,cells=tuple(cells))
  worker=CorrectedFishingRuntimeWorker(self.path/'live.sqlite',self.ext,sha(99),U(777),key(118),key(119),key(120),explicit=True,create=True);self.common.host=worker
  try:
   t=self.now+1;nonce,bobber=U(10),U(11)
   connections=(worker.db,self.paid.db,self.j.db,self.common.db);before=tuple(c.total_changes for c in connections)
   cue,tag=worker.cue_frame(t)
   self.assertEqual(tuple(c.total_changes for c in connections),before,'bootstrap visual cue must never mutate any durable lane')
   def send(phase,now,payload,nonce=nonce,bobber=bobber):
    ra,rt=live_sign(REQUEST,dict(scope=worker.scope,boot=worker.boot,phase=phase,owner=self.owner,session=self.session,nonce=nonce,bobber=bobber,observed=now,payload=payload),worker.req);a,b=worker.ingest(ra,rt,now);self.assertEqual(worker.ingest(ra,rt,now),(a,b))
    before=tuple(c.total_changes for c in connections);self.assertEqual(worker.ingest(ra,rt,now+100),(a,b));self.assertEqual(tuple(c.total_changes for c in connections),before,'historical exact ACK may be recovered read-only, never replay native effects')
    return live_parse(ACK,a,b,worker.ack)
   def wrap(w):return dict(raw=w.raw.hex(),tag=w.tag.hex())
   req=dict(rod=rod,selected=7,bank=list(x.BANKS[0]),callback=1000,profileSha=sha(1),originSha=sha(2),cueRaw=cue.hex(),cueTag=tag.hex())
   l=send('LEASE',t,req);self.assertEqual(l['phase'],'LEASED');lr=bytes.fromhex(l['payload']['lease']);lease=live_parse(LEASE,lr,bytes.fromhex(l['payload']['leaseTag']),worker.ack)
   stale_raw,stale_tag=live_sign(REQUEST,dict(scope=worker.scope,boot=worker.boot,phase='LEASE',owner=self.owner,session=self.session,nonce=U(23),bobber=U(24),observed=t,payload=req),worker.req)
   before=tuple(c.total_changes for c in connections)
   with self.assertRaisesRegex(ValueError,'fresh native Fishing authority expired'):worker.ingest(stale_raw,stale_tag,t+13)
   self.assertEqual(tuple(c.total_changes for c in connections),before)
   with self.assertRaises(ValueError):send('LEASE',t+1,req,nonce=U(20),bobber=U(21))
   tick=t+5;r=fishing.Ready(self.owner,self.world,self.deployment,self.session,nonce,bobber,tick,1005,rod,fishing.h(lr),lease['cueSha']);rw=x.sign_native(fishing.READY,r.fields(),self.native[0]);o=fishing.order(self.book,r,self.hs.b,rw,self.native[0]);aw=self.actor(o,left=39)
   a=send('READY',tick,dict(ready=wrap(rw),actor=wrap(aw),snapshot=asdict(self.hs.b)));self.assertEqual(a['phase'],'RESERVED');p=plan_doc(owner_canonical(a['payload']['plan']));g=a['payload']['generation'];base=dict(plan=p.body(),generation=g)
   self.assertEqual(send('RESERVED_FROZEN',tick+1,base)['phase'],'FROZEN')
   self.assertEqual(self.common.outstanding(p.owner)[:2],(p,'reserved'));self.assertEqual(self.paid.row(p)[0][0],'PREPARED')
   with self.assertRaises(ValueError):send('PREPARED_FROZEN',tick+1,base)
   v=self.ext.retained(g,p,tick+1);pw=self.prepared(p,o,v,60,61,tick+2);self.assertEqual(send('PREPARED',tick+2,dict(base,proof=wrap(pw)))['phase'],'PREPARED')
   self.assertEqual(self.common.outstanding(p.owner)[:2],(p,'reserved'));self.assertEqual(self.paid.row(p)[0][0],'PREPARED')
   dispatch=send('PREPARED_FROZEN',tick+3,base);due=dispatch['payload']['due'];self.assertEqual(dispatch['phase'],'DISPATCH')
   self.assertEqual(self.common.outstanding(p.owner)[:2],(p,'started'));self.assertEqual(self.paid.row(p)[0][0],'STARTED')
   sp=fishing.Spawn(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,o.ready_sha,r.lease_sha,U(60),U(61),due,r.callback_tick+due-r.world_tick,True,True);sw=x.sign_native(fishing.SPAWN,sp.fields(),self.native[1]);es=fishing.EntitySave(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,sp.entity,sp.pokemon,fishing.h(sw.raw),due+1,sha(20),sha(21),True);ew=x.sign_native(fishing.ENTITY,es.fields(),self.native[2])
   a=send('OUTCOME',due+1,dict(base,spawn=wrap(sw),entity=wrap(ew)));self.assertEqual(a['phase'],'XP_DISPATCH');save_due=a['payload']['due'];mark=dict(a['payload']['marker'],nativeFileSha=sha(25));ww=x.sign_native(fishing.WIRE,mark,self.native[4])
   case=os.getenv('ORIGINS_CORRECTED_FISHING_RUNTIME_XP_CASE')
   if case:Path(case).write_bytes(owner_canonical([dict(fields=a['payload']['marker'],before=asdict(o.before))]))
   golden=os.getenv('ORIGINS_CORRECTED_FISHING_RUNTIME_XP_GOLDEN')
   if golden:
    out=next(json.loads(l.split('CORRECTED_FISHING_GOLDEN ',1)[1]) for l in Path(golden).read_text().splitlines() if 'CORRECTED_FISHING_GOLDEN ' in l);ww=fishing.Wire(out['raw'].encode(),bytes.fromhex(out['tag']));mark=json.loads(ww.raw);self.assertEqual({k:v for k,v in mark.items() if k!='nativeFileSha'},a['payload']['marker'])
   with self.assertRaises(ValueError):send('SAVED',save_due,dict(base,proof=wrap(x.sign_native(fishing.WIRE,dict(mark,tick=save_due-1),self.native[4]))))
   self.assertEqual(send('SAVED',save_due,dict(base,proof=wrap(ww)))['phase'],'SETTLED');self.assertEqual(self.paid.level(self.owner),(8,1,1));v=self.ext.retained(g,p,save_due)
   term=dict(schema=x.TERMINAL,**x.native_identity(r),generation=g,entity=sp.entity,pokemon=sp.pokemon,spawn_sha=v['spawnSha'],entity_proof_sha=v['entityProofSha'],observed=save_due+5,flush_tick=save_due+6,entity_file_sha=sha(50),removal_reason='KILLED',actual_terminal=True,explicit_flush=True,durable_absence=True)
   retired=send('TERMINAL',save_due+6,dict(base,proof=wrap(x.sign_native(x.TERMINAL,term,key(117)))));self.assertEqual(retired['phase'],'RETIRED')
   self.assertEqual(json.loads(worker.cue_frame(retired['payload']['readyAt']-1)[0])['available'],False)
   self.assertEqual(json.loads(worker.cue_frame(retired['payload']['readyAt'])[0])['available'],True)
   out=os.getenv('ORIGINS_CORRECTED_FISHING_WORKER_WIRE_CASE')
   if out:Path(out).write_text(json.dumps([[x.hex() for x in row] for row in worker.db.execute('SELECT raw,tag,ack,ackTag FROM transport ORDER BY rowid')]))
  finally:worker.close()
 def test_native_preparation_or_due_failure_keeps_reservation_expirable(self):
  from corrected_fishing_runtime_worker import CorrectedFishingRuntimeWorker,REQUEST,ACK,LEASE,sign as live_sign,parse as live_parse
  from corrected_profession_worker import plan_doc
  from stage33_cook_paid import fingerprint
  rod=fingerprint('{count:1,id:"minecraft:fishing_rod"}');cells=[None]*41;cells[7]=fishing.Cell(rod,1,None,None);self.hs.b=replace(self.hs.b,cells=tuple(cells))
  worker=CorrectedFishingRuntimeWorker(self.path/'failed-prepare.sqlite',self.ext,sha(99),U(777),key(118),key(119),key(120),explicit=True,create=True);self.common.host=worker
  try:
   now=self.now+1
   def wrap(w):return dict(raw=w.raw.hex(),tag=w.tag.hex())
   for seq in (1,2):
    t=now;nonce,bobber=U(30+seq*10),U(31+seq*10);cue,tag=worker.cue_frame(t)
    def send(phase,when,payload):
     raw,seal=live_sign(REQUEST,dict(scope=worker.scope,boot=worker.boot,phase=phase,owner=self.owner,session=self.session,nonce=nonce,bobber=bobber,observed=when,payload=payload),worker.req)
     return live_parse(ACK,*worker.ingest(raw,seal,when),worker.ack)
    req=dict(rod=rod,selected=7,bank=list(x.BANKS[0]),callback=1000,profileSha=sha(1),originSha=sha(2),cueRaw=cue.hex(),cueTag=tag.hex())
    l=send('LEASE',t,req);lr=bytes.fromhex(l['payload']['lease']);lease=live_parse(LEASE,lr,bytes.fromhex(l['payload']['leaseTag']),worker.ack)
    tick=t+1;r=fishing.Ready(self.owner,self.world,self.deployment,self.session,nonce,bobber,tick,1001,rod,fishing.h(lr),lease['cueSha']);rw=x.sign_native(fishing.READY,r.fields(),self.native[0]);o=fishing.order(self.book,r,self.hs.b,rw,self.native[0]);aw=self.actor(o,left=12)
    a=send('READY',tick,dict(ready=wrap(rw),actor=wrap(aw),snapshot=asdict(self.hs.b)));p=plan_doc(owner_canonical(a['payload']['plan']));g=a['payload']['generation'];base=dict(plan=p.body(),generation=g)
    self.assertEqual(send('RESERVED_FROZEN',tick+1,base)['phase'],'FROZEN')
    if seq==2:
     v=self.ext.retained(g,p,tick+1);pw=self.prepared(p,o,v,190,191,tick+2)
     self.assertEqual(send('PREPARED',tick+2,dict(base,proof=wrap(pw)))['phase'],'PREPARED')
     with self.assertRaisesRegex(ValueError,'before STARTED'):send('PREPARED_FROZEN',p.expires-1,base)
    self.assertEqual(self.common.outstanding(p.owner)[:2],(p,'reserved'));self.assertEqual(self.paid.row(p)[0][0],'PREPARED')
    self.assertEqual(send('EXPIRE',p.expires+1,base)['phase'],'EXPIRED');self.assertIsNone(self.common.outstanding(p.owner));self.assertEqual(self.paid.row(p)[0][0],'EXPIRED');self.assertEqual(self.paid.level(self.owner),(0,1,0));self.assertEqual(self.ext.retained(g,p,p.expires+1)['phase'],'RETIRED')
    now=p.expires+2
  finally:worker.close()
 def test_unused_lease_cancellation_and_no_paid_mutation(self):
  from corrected_fishing_runtime_worker import CorrectedFishingRuntimeWorker,REQUEST,ACK,LEASE,sign as live_sign,parse as live_parse
  from stage33_cook_paid import fingerprint
  worker=CorrectedFishingRuntimeWorker(self.path/'unused.sqlite',self.ext,sha(99),U(777),key(118),key(119),key(120),explicit=True,create=True)
  try:
   t=self.now+1;rod=fingerprint('{count:1,id:"minecraft:fishing_rod"}');nonce,bobber=U(30),U(31);cue,tag=worker.cue_frame(t)
   def send(phase,now,payload,nonce=nonce,bobber=bobber):
    r,a=live_sign(REQUEST,dict(scope=worker.scope,boot=worker.boot,phase=phase,owner=self.owner,session=self.session,nonce=nonce,bobber=bobber,observed=now,payload=payload),worker.req)
    q=worker.ingest(r,a,now);return live_parse(ACK,*q,worker.ack)
   req=dict(rod=rod,selected=7,bank=list(x.BANKS[0]),callback=1000,profileSha=sha(1),originSha=sha(2),cueRaw=cue.hex(),cueTag=tag.hex())
   ack=send('LEASE',t,req);lease_raw=bytes.fromhex(ack['payload']['lease']);leaseSha=fishing.h(lease_raw);connections=(self.paid.db,self.j.db,self.common.db);before=tuple(c.total_changes for c in connections)
   with self.assertRaises(ValueError):send('ABANDON',t+1,dict(leaseSha=sha(0)))
   with self.assertRaises(ValueError):send('ABANDON',t+1,dict(leaseSha=leaseSha),nonce=U(31),bobber=U(32))
   self.assertEqual(send('ABANDON',t+1,dict(leaseSha=leaseSha))['phase'],'ABANDONED')
   self.assertEqual(send('ABANDON',t+2,dict(leaseSha=leaseSha))['phase'],'ABANDONED')
   self.assertEqual(tuple(c.total_changes for c in connections),before)
   self.assertEqual(worker.db.execute('SELECT phase FROM leases').fetchall(),[('ABANDONED',)])
   self.assertEqual(self.common.outstanding(self.owner),None)
   self.assertEqual(send('LEASE',t+3,req,nonce=U(50),bobber=U(51))['phase'],'LEASED')
   with self.assertRaises(ValueError):send('LEASE',t+4,req,nonce=U(30),bobber=U(31))
   out=os.getenv('ORIGINS_CORRECTED_FISHING_CANCEL_WIRE_CASE')
   if out:Path(out).write_text(json.dumps([[x.hex() for x in row] for row in worker.db.execute('SELECT raw,tag,ack,ackTag FROM transport ORDER BY rowid')]))
  finally:worker.close()
 def test_known_empty_after_actual_attempt_retires_only_after_zero_xp_payment(self):
  tick=self.now+20;p,o,tag=self.plan(tick,10,1);v=self.ext.reserve(p,self.actor(o),tick);g=v['generation'];self.ext.prepared(g,p,self.prepared(p,o,v,60,61,tick+1),tick+1);self.common.start(p,tag,tick+2);self.paid.start(self.hs,p);due=tick+5;self.ext.schedule(g,p,tick+2,due)
  r=o.ready;e=fishing.Empty(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,o.ready_sha,r.lease_sha,due,r.callback_tick+5,True,True,True,sha(31));bad=replace(e,durable_empty_site=False)
  with self.assertRaises(ValueError):self.ext.known_empty(g,p,bad,x.sign_native(fishing.EMPTY,bad.fields(),self.native[3]),due)
  wire=x.sign_native(fishing.EMPTY,e.fields(),self.native[3]);v=self.ext.known_empty(g,p,e,wire,due);self.assertEqual(v['phase'],'EMPTY')
  with self.assertRaises(ValueError):self.ext.expire(g,p,p.expires+1)
  out=self.paid.attach(self.hs,p,empty=e,empty_wire=wire);self.assertEqual(out.award,0);self.hs.b=out.after;self.hs.tick=due+1;m=fishing.fields(out,p,self.hs.tick);m['nativeFileSha']=sha(32);self.hs.wire=x.sign_native(fishing.WIRE,m,self.native[4]);value=self.paid.recover(self.hs,p)
  settle=hmac.digest(self.common_keys['FISHING'],OWNER_DOMAIN+b'SETTLE\0'+owner_canonical(value.body()),'sha256');self.common.settle(value,settle);v=self.ext.release_paid(g,p,due+1);self.assertEqual((v['phase'],v['readyAt']),('RETIRED',due+601));self.assertEqual(self.paid.level(self.owner),(0,1,0))
  with self.j.txn():self.assertEqual(self.physical.active_refs_locked(),set());self.assertEqual(self.physical.identity_locked(uid(61))['mode'],x.MODE)
  changed=dict(self.extdoc,source='e'*64);bad=sign(x.APPROVAL,changed,key(113))
  with self.assertRaises(ValueError):x.CorrectedFishingPhysicalFence(self.physical,self.paid,*bad,key(113),key(114),key(115),key(116),key(117),due+2,explicit=True)
if __name__=='__main__':unittest.main()
