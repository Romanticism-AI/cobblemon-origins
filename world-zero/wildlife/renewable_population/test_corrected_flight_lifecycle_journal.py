"""Actual SQLite/shared global ID burn and one-use pilot control; detached only."""
import os,sys,tempfile,unittest
from pathlib import Path
W=Path(__file__).resolve().parents[2];sys.path.insert(0,str(W/'encounters'))
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,PACKSET,POLICY as BASE_GUARDIAN,GEOMETRY as BASIS,PAIR,SOLO,canonical,digest
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PHYSICAL_APPROVAL,ORDINARY,CAPTURE,POLICY as BASE_POLICY,MODES
from corrected_flight_lifecycle_journal import Journal,APPROVAL,MODE,SLOT,POLICY,KEYS,PREPARED,BOUND,ARM,END,FLUSH,ABSENCE,START,wire
def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sha(i):return f'{i:064x}'
class Test(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.now=2**34;self.path=Path(self.t.name)/'shared.db'
  self.scope=dict(deployment=uid(90),world=uid(91),archive='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba',stage='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65',packset=PACKSET,policy=BASE_GUARDIAN,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
  self.guard_keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
  self.guard=wire(DEPLOYMENT,dict(scope=self.scope,keys={k:digest(v) for k,v in self.guard_keys.items()},issued=self.now,expires=self.now+10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=sha(1),rawWitnessRetentionSha=sha(2),puzzleInstallationSha=sha(3),nativeHostProofSha=sha(4)),key(99))
  self.physical=wire(PHYSICAL_APPROVAL,dict(scope=self.scope,policySha=BASE_POLICY,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(71)),modes=sorted(MODES),issued=self.now,expires=self.now+9999),key(70))
  self.keys={k:key(i+80) for i,k in enumerate(KEYS)};self.auth=wire(APPROVAL,dict(scope=self.scope,mode=MODE,slot=SLOT,policy=POLICY,basePhysicalApproval=digest(self.physical[0]),review='explicit-flight-pilot-no-activation-or-reward',key=digest(key(73)),nativeKeys={k:digest(v) for k,v in self.keys.items()},issued=self.now,expires=self.now+9000),key(72))
  self.open(self.now)
 def open(self,now):
  self.j=SelectedJournal(self.path,*self.guard,key(99),self.guard_keys,now,explicit=True);self.p=CorrectedPhysicalModeFence(self.j,*self.physical,key(70),key(71),now,explicit=True);self.f=Journal(self.p,*self.auth,key(72),key(73),self.keys,now,explicit=True)
 def tearDown(self):
  self.j.close();self.t.cleanup()
 def common(self,g=1,e=1,p=2):return dict(scope=self.scope,mode=MODE,slot=SLOT,policy=POLICY,generation=g,entity=uid(e),pokemon=uid(p))
 def prepared(self,t,g=1,e=1,p=2):return wire(PREPARED,dict(**self.common(g,e,p),species='cobblemon:spearow',level=2,positionMilli=START,originalUnowned=True,markerPresent=False,observed=t),self.keys['prepared'])
 def bind(self,t,c=None):
  c=self.common() if c is None else c;r=self.f.inspect(t)
  return self.f.bind(*wire(BOUND,dict(**c,preparedSha=r['preparedSha'],insertSha=r['insertSha'],species='cobblemon:spearow',level=2,positionMilli=START,stockAssociation=True,markerPresent=False,originalUnowned=True,observed=t),self.keys['bound']),t)
 def arm(self,t,observed=None):
  r=self.f.inspect(t);return self.f.arm(*wire(ARM,dict(**self.common(),boundSha=r['boundSha'],dueSha=r['dueSha'],due=r['due'],observed=r['due'] if observed is None else observed,positionMilli=START,stockAssociation=True,markerPresent=True,nativeGuardMounted=True,noGravity=True,flyPose=True),self.keys['arm']),t)
 def terminal(self,t,status='LANDED',moves=107):
  r=self.f.inspect(t);return self.f.terminal(*wire(END,dict(**self.common(),armSha=r['armSha'],dueSha=r['dueSha'],status=status,moves=moves,positionMilli=START,markerPresent=True,nativeGuardMounted=True,landingPose=status=='LANDED',noGravity=status!='LANDED',observed=t),self.keys['terminal']),t)
 def retire(self,t):
  r=self.f.inspect(t);self.f.removal(t-1,'CIRCUIT_COMPLETED' if r['phase']=='STOPPED' else 'HELD_OR_UNCERTAIN');r=self.f.inspect(t);doc=dict(**self.common(),boundSha=r['boundSha'],dueSha=r['dueSha'],armSha=r['armSha'],endSha=r['endSha'],removeSha=r['removeSha'],observed=t-1,flushTick=t,boot=uid(45),actualRemoval=True,explicitFlush=True,loadedAbsence=True)
  f,ft=wire(FLUSH,doc,self.keys['flush']);a,at=wire(ABSENCE,dict(**doc,flushSha=digest(f),entityFileSha=sha(33),durableNativeAbsence=True,flightOnly=True,rewardDelivered=False),self.keys['absence'])
  return self.f.retire(f,ft,a,at,t)
 def test_one_use_actual_sqlite_reopen_and_global_alias(self):
  n=self.now;slot=sorted(self.p.sites)[0];self.f.reserve(*self.prepared(n+1),n+1)
  with self.assertRaises(ValueError),self.j.txn():self.p.reserve_locked(CAPTURE,slot,1,uid(1),uid(7),sha(9),n+2)
  with self.assertRaises(ValueError),self.j.txn():self.p.reference_locked((uid(2),))
  with self.assertRaises(ValueError),self.j.txn():self.p.reserve_locked(ORDINARY,SLOT,1,uid(4),uid(5),sha(10),n+2)
  with self.assertRaises(ValueError):self.f.reserve(*self.prepared(n+2,g=2,e=4,p=5),n+2)
  self.bind(n+3)
  with self.assertRaises(ValueError):self.f.schedule(n+4,n+4)
  self.f.schedule(n+4,n+7)
  with self.assertRaises(ValueError):self.f.schedule(n+5,n+8)
  self.j.close();self.open(n+6)
  with self.assertRaises(ValueError):self.arm(n+6)
  with self.assertRaises(ValueError):self.arm(n+7,observed=n+6)
  self.arm(n+7)
  with self.assertRaises(ValueError):self.arm(n+7)
  with self.assertRaises(ValueError):self.terminal(n+8,moves=1)
  self.terminal(n+114);self.retire(n+116)
  self.j.close();self.open(n+117)
  self.assertEqual(self.f.inspect(n+117)['phase'],'RETIRED')
  with self.assertRaises(ValueError):self.f.reserve(*self.prepared(n+118,g=2,e=1,p=8),n+118)
  self.f.reserve(*self.prepared(n+118,g=2,e=8,p=9),n+118)
 def test_restart_with_uncertain_scheduled_original_never_rearms(self):
  n=self.now;self.f.reserve(*self.prepared(n+1),n+1);self.bind(n+2);self.f.schedule(n+3,n+5)
  self.j.close();self.open(n+100)
  self.assertEqual(self.f.inspect(n+100)['phase'],'SCHEDULED')
  with self.assertRaises(ValueError):self.arm(n+100)
  with self.assertRaises(ValueError):self.f.schedule(n+100,n+102)
  with self.assertRaises(ValueError):self.f.reserve(*self.prepared(n+100,g=2,e=8,p=9),n+100)
  self.retire(n+101);self.assertEqual(self.f.inspect(n+101)['phase'],'RETIRED')
 def test_lost_signed_head_refuses_even_if_rows_exist(self):
  n=self.now;self.f.reserve(*self.prepared(n+1),n+1)
  with self.j.txn():self.j.db.execute('DELETE FROM corrected_flight_head')
  with self.assertRaises(ValueError):self.f.inspect(n+2)
if __name__=='__main__':unittest.main()
