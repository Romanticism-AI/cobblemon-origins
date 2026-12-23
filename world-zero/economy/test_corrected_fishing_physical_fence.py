"""Exact independent Fishing global physical extension, detached signed fixtures.
Real selected+common SQLite stores, actual 49-guard Woodland source. No native
gameplay, packet authorization, or fabricated active deployment.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest,os,hmac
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
 def guardian(self,actor,session,lead,tick,offset):
  roster=[dict(actor=actor,session=session,lead=lead,realm='zapdos',level=10,root='F003',species='cobblemon:magikarp',className='Warrior',profileProofSha=sha(12))]
  p=dict(scope=self.scope,run=uid(offset),site='reedglass',mode='solo',nonce=uid(offset+1),seats=[[actor,session,lead]],issued=tick,expires=tick+100)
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
  guard,_=self.guardian(uid(42),uid(43),uid(44),t,500)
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
  self.assertEqual(self.paid.level(self.owner),(8,1,1))
  with self.j.txn():self.assertEqual(self.physical.active_refs_locked(),set())
  term=dict(schema=x.TERMINAL,**x.native_identity(r),generation=g,entity=sp.entity,pokemon=sp.pokemon,spawn_sha=v['spawnSha'],entity_proof_sha=v['entityProofSha'],observed=due+10,flush_tick=due+11,entity_file_sha=sha(50),removal_reason='KILLED',actual_terminal=True,explicit_flush=True,durable_absence=True)
  bad=dict(term,durable_absence=False)
  with self.assertRaises(ValueError):self.ext.terminal(g,p,x.sign_native(x.TERMINAL,bad,key(117)),due+11)
  v=self.ext.terminal(g,p,x.sign_native(x.TERMINAL,term,key(117)),due+11);self.assertEqual(v['readyAt'],due+11+600)
  with self.j.txn():self.assertEqual(self.physical.identity_locked(uid(61))['mode'],x.MODE)
  t=v['readyAt'];p2,o2,tag2=self.plan(t,80,2);self.assertEqual(self.ext.reserve(p2,self.actor(o2),t)['generation'],2)
  # Database loss is an explicit hold rather than a new free Fishing site.
  row=self.j.db.execute('SELECT * FROM corrected_fishing_generation WHERE generation=2').fetchone();self.j.db.execute('DELETE FROM corrected_fishing_generation WHERE generation=2')
  with self.assertRaises(ValueError):self.ext.retained(2,p2,t)
  self.j.db.execute('INSERT INTO corrected_fishing_generation VALUES(?,?,?,?,?)',row)
  burn=self.j.db.execute('SELECT * FROM corrected_physical_identity WHERE id=?',(uid(60),)).fetchone();self.j.db.execute('DELETE FROM corrected_physical_identity WHERE id=?',(uid(60),))
  with self.assertRaises(ValueError):self.ext.retained(2,p2,t)
  self.j.db.execute('INSERT INTO corrected_physical_identity VALUES(?,?,?,?,?,?,?)',burn);self.assertEqual(self.ext.retained(2,p2,t)['phase'],'RESERVED')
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
