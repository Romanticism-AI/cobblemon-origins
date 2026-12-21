"""Fixture protocol + real SQLite transactions only. No native host or actual spawn."""
import tempfile,unittest,threading,subprocess,sys
from pathlib import Path
from uuid import UUID,uuid4
from concurrent.futures import ThreadPoolExecutor
from cadence import (RenewablePopulation,NativeAuthority,Scope,Receipt,Refused,Conflict,
    _digest,candidate_policy,NAME)
POLICY=Path(__file__).with_name('commercial_slots_candidate.json')
A='leegrass-moss-seam/bed-01';B='splitweir-silt-verge/bed-01'
NIGHT='east-hollow-calcite/bed-01'
def uid(i):return UUID(int=i)
class FixtureAuthority(NativeAuthority):
    # Explicit synthetic test-only verifier, never an actual native producer.
    def review(self,kind,scope,expected,opaque):
        if opaque is False:return None
        serial=opaque if isinstance(opaque,str) else _digest([kind,uuid4().hex])
        return Receipt(serial,_digest([kind,scope.fields(),dict(expected)]))
class Cases(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.scope=Scope(uid(1),uid(2))
        self.auth=FixtureAuthority();self.x=RenewablePopulation(self.base,self.scope,POLICY,self.auth,fresh=True,review=True)
        self.addCleanup(lambda:self.x.close())
    def spawn(self,slot=A,e=10,p=11,now=100):
        gen=self.x.reserve_spawn(slot,uid(e),uid(p),now,6000,now+10,True)
        self.x.bind_spawn(slot,gen,uid(e),uid(p),now+10,now+10,True)
        return gen
    def claim(self,slot=A,g=1,e=10,p=11,a=20,session=21,now=111):
        return self.x.claim_engagement(slot,g,uid(e),uid(p),uid(a),uid(session),now,True)
    def battle(self,slot=A,g=1,e=10,p=11,a=20,session=21,battle=22,now=112):
        self.x.begin_battle(slot,g,uid(e),uid(p),uid(a),uid(session),uid(battle),now,now,True)
    def terminal(self,slot=A,g=1,e=10,p=11,now=113,a=20,s=21,b=22):
        self.x.record_terminal(slot,g,uid(e),uid(p),now,now,'NATIVE_PVW_DEFEAT',True,actor=uid(a),session=uid(s),battle=uid(b))
    def reopen(self):
        self.x.close();self.x=RenewablePopulation(self.base,self.scope,POLICY,self.auth,review=True)
    def test_policy_scope_and_night(self):
        self.assertEqual(len(candidate_policy(POLICY)),14)
        self.assertNotIn(NIGHT,self.x.eligible(1,4000));self.assertIn(NIGHT,self.x.eligible(1,15000))
        self.assertIn(A,self.x.eligible(1,4000))
        with self.assertRaises(Refused):self.x.reserve_spawn(NIGHT,uid(10),uid(11),1,4000,11,True)
        with self.assertRaises(Refused):RenewablePopulation(self.base,Scope(uid(7),uid(2)),POLICY,self.auth,review=True)
    def test_default_no_authority_and_namespace(self):
        with self.assertRaises(Refused):RenewablePopulation(self.base,self.scope,POLICY,NativeAuthority(),review=True)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'origins-signed-identity-fence.v1').touch()
            with self.assertRaises(Refused):RenewablePopulation(p,self.scope,POLICY,self.auth,fresh=True,review=True)
    def test_spawn_needs_exact_event_and_fresh_proof(self):
        with self.assertRaises(Refused):self.x.reserve_spawn(A,uid(10),uid(11),100,6000,110,False)
        g=self.x.reserve_spawn(A,uid(10),uid(11),100,6000,110,True)
        with self.assertRaises(Refused):self.x.bind_spawn(A,g,uid(10),uid(11),109,109,True)
        with self.assertRaises(Refused):self.x.bind_spawn(A,g,uid(10),uid(11),110,110,False)
        self.x.bind_spawn(A,g,uid(10),uid(11),110,110,True)
        with self.assertRaises(Refused):self.x.bind_spawn(A,g,uid(10),uid(11),110,110,True)
    def test_cross_site_concurrency_and_aliases(self):
        self.spawn()
        with self.assertRaises(Conflict):self.x.reserve_spawn(B,uid(11),uid(90),111,6000,121,True)
        self.spawn(B,30,31,111)
        self.assertEqual(self.x.snapshot(A)['state'],'BOUND');self.assertEqual(self.x.snapshot(B)['state'],'BOUND')
        self.claim(now=122);self.claim(B,e=30,p=31,a=40,session=41,now=122)
        self.assertEqual(self.x.snapshot(A)['engage'],'RESERVED');self.assertEqual(self.x.snapshot(B)['engage'],'RESERVED')
    def test_actor_cannot_hoard_independent_slots(self):
        self.spawn();self.spawn(B,30,31,111);self.claim(now=122)
        with self.assertRaises(Conflict):self.claim(B,e=30,p=31,a=20,session=55,now=122)
        with self.assertRaises(Conflict):self.claim(B,e=30,p=31,a=55,session=21,now=122)
        self.claim(B,e=30,p=31,a=40,session=41,now=122)
    def test_first_claim_concurrent_same_site(self):
        self.spawn()
        barrier=threading.Barrier(2)
        def contender(a):
            y=RenewablePopulation(self.base,self.scope,POLICY,self.auth,review=True)
            try:
                barrier.wait()
                try:y.claim_engagement(A,1,uid(10),uid(11),uid(a),uid(a+100),111,True);return True
                except Refused:return False
            finally:y.close()
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(contender,(20,30)))
        self.assertEqual(sum(results),1)
    def test_parallel_different_site_prepare(self):
        barrier=threading.Barrier(2)
        def contender(slot,e):
            y=RenewablePopulation(self.base,self.scope,POLICY,self.auth,review=True)
            try:
                barrier.wait()
                return y.reserve_spawn(slot,uid(e),uid(e+1),100,6000,110,True)
            finally:y.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            x=pool.submit(contender,A,10);y=pool.submit(contender,B,30);self.assertEqual((x.result(),y.result()),(1,1))
    def test_native_battle_disconnect_is_not_terminal(self):
        self.spawn();self.claim();self.battle()
        with self.assertRaises(Refused):self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),300,'DISCONNECTED_IDLE',True)
        with self.assertRaises(Refused):self.x.record_terminal(A,1,uid(10),uid(11),300,300,'UNLOAD',True)
        with self.assertRaises(Refused):self.x.reserve_spawn(A,uid(50),uid(51),300,6000,310,True)
        self.reopen()
        self.assertEqual(self.x.snapshot(A)['engage'],'BATTLE')
    def test_battle_abort_releases_only_actual_alive(self):
        self.spawn();self.claim();self.battle()
        with self.assertRaises(Refused):self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),113,'NATIVE_BATTLE_ABORT_SURVIVED',False,event_tick=112)
        self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),113,'NATIVE_BATTLE_ABORT_SURVIVED',True,event_tick=112)
        self.assertEqual(self.x.snapshot(A)['state'],'BOUND')
        self.claim(a=30,session=31,now=114)
    def test_idle_timeout_only_after_native_idle_readback(self):
        self.spawn();self.claim()
        with self.assertRaises(Refused):self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),170,'EXPIRED_IDLE',True)
        with self.assertRaises(Refused):self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),171,'EXPIRED_IDLE',False)
        self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),171,'EXPIRED_IDLE',True)
        self.assertEqual(self.x.snapshot(A)['state'],'BOUND')
    def test_actual_terminal_saved_absence_and_next_generation(self):
        self.spawn();self.claim();self.battle()
        with self.assertRaises(Refused):self.terminal(b=99)
        self.terminal()
        with self.assertRaises(Refused):self.x.confirm_saved_absence(A,1,uid(10),uid(11),114,113,True)
        with self.assertRaises(Refused):self.x.confirm_saved_absence(A,1,uid(10),uid(11),114,114,False)
        self.reopen()
        self.assertEqual(self.x.snapshot(A)['state'],'TERMINAL')
        due=self.x.confirm_saved_absence(A,1,uid(10),uid(11),114,114,True)
        self.assertTrue(714<=due<=1014);self.assertNotIn(A,self.x.eligible(due-1,6000))
        with self.assertRaises(Refused):self.x.reserve_spawn(A,uid(30),uid(31),due-1,6000,due+9,True)
        self.reopen();self.assertEqual(self.x.snapshot(A)['due'],due)
        with self.assertRaises(Conflict):self.x.reserve_spawn(A,uid(10),uid(90),due,6000,due+10,True)
        self.assertEqual(self.spawn(A,50,51,due),2)
        with self.assertRaises(Refused):self.x.confirm_saved_absence(A,1,uid(10),uid(11),due+11,due+11,True)
        historical=self.x.db.execute('SELECT phase FROM generations WHERE slot=? AND generation=1',(A,)).fetchone()[0]
        self.assertEqual(historical,'RETIRED')
    def test_restart_fences_pending_but_preserves_other_live(self):
        self.spawn()
        g=self.x.reserve_spawn(B,uid(30),uid(31),111,6000,121,True)
        self.reopen();self.assertEqual(self.x.recover_restart(112,True),1)
        self.assertEqual(self.x.snapshot(B)['state'],'FENCED')
        self.assertEqual(self.x.snapshot(A)['state'],'BOUND')
        with self.assertRaises(Refused):self.x.bind_spawn(B,g,uid(30),uid(31),121,121,True)
        with self.assertRaises(Refused):self.x.reserve_spawn(B,uid(50),uid(51),10000,6000,10010,True)
    def test_subprocess_reopen_preserves_active_and_cooldown(self):
        self.spawn();self.claim();self.battle();self.terminal()
        due=self.x.confirm_saved_absence(A,1,uid(10),uid(11),114,114,True)
        self.spawn(B,30,31,114)
        code="""
from pathlib import Path
from test_cadence import *
import sys
x=RenewablePopulation(Path(sys.argv[1]),Scope(uid(1),uid(2)),POLICY,FixtureAuthority(),review=True)
assert x.snapshot(A)['state']=='COOLDOWN' and x.snapshot(A)['due']==int(sys.argv[2])
assert x.snapshot(B)['state']=='BOUND'
x.close()
"""
        subprocess.run([sys.executable,'-B','-c',code,str(self.base),str(due)],check=True,timeout=10,cwd=Path(__file__).parent)
    def test_native_terminal_cannot_predate_battle_or_engagement(self):
        self.spawn();self.claim();self.battle(now=112)
        with self.assertRaises(Refused):self.x.record_terminal(A,1,uid(10),uid(11),113,111,'NATIVE_PVW_DEFEAT',True,actor=uid(20),session=uid(21),battle=uid(22))
        self.assertEqual(self.x.snapshot(A)['state'],'BOUND')
    def test_replay_proof_and_clock_regression(self):
        serial='a'*64
        self.x.reserve_spawn(A,uid(10),uid(11),100,6000,110,serial)
        with self.assertRaises(Conflict):self.x.reserve_spawn(B,uid(30),uid(31),100,6000,110,serial)
        with self.assertRaises(Refused):self.x.reserve_spawn(B,uid(30),uid(31),99,6000,109,True)
        self.assertEqual(self.x.snapshot(B)['generation'],0)
    def test_native_stock_despawn_and_capture_are_separate(self):
        self.spawn();self.claim()
        with self.assertRaises(Refused):self.x.record_terminal(A,1,uid(10),uid(11),112,112,'NATIVE_STOCK_DESPAWN',True)
        with self.assertRaises(Refused):self.x.record_terminal(A,1,uid(10),uid(11),112,112,'NATIVE_CAPTURE',True,actor=uid(30),session=uid(31))
        self.x.record_terminal(A,1,uid(10),uid(11),112,112,'NATIVE_CAPTURE',True,actor=uid(20),session=uid(21))
        with self.assertRaises(Refused):self.x.confirm_saved_absence(A,1,uid(10),uid(11),113,113,False)
        self.assertEqual(self.x.snapshot(A)['state'],'TERMINAL')
    def test_actual_namespace_replacement_refused(self):
        file=self.base/NAME
        file.rename(self.base/'replaced.sqlite')
        file.touch(mode=0o600)
        with self.assertRaises(Refused):self.x.snapshot(A)
if __name__=='__main__':unittest.main()
