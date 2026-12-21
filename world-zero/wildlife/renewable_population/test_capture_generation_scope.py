"""Fresh exact mode seam fixtures only. No capture payment, native catch or terminal."""
import tempfile,unittest,hmac
from pathlib import Path
from capture_generation_scope import *
from fifty_scope import FiftyPopulation,FiftyAuthority
from test_cadence import uid
F=Path(__file__).with_name('fifty_slots_candidate.json');N=b'n'*32;R=b'r'*32;K=b'k'*32
def fixture(k,s,e,g=None,b=None):
    rg=canonical(g) if g else None;bg=canonical(b) if b else None
    n=hmac.digest(N,canonical([DOMAIN,k,s.fields(),e,sha256(rg).hexdigest() if rg else None,sha256(bg).hexdigest() if bg else None]),'sha256')
    return ModeEnvelope(n,rg,hmac.digest(R,rg,'sha256') if rg else None,bg,hmac.digest(K,bg,'sha256') if bg else None)
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name);self.s=CaptureStageScope(uid(1),uid(2));self.a=CaptureModeAuthority(F,N,R,K)
    self.ns=dict(slots=sorted(self.a.slots),candidateRates=POLICY,namespace=NAME)
    self.x=ModePopulation(self.path,self.s,F,self.a,fresh=True,review=fixture('FRESH_NAMESPACE',self.s,self.ns))
    self.slot=next(x for x in self.a.slots.values() if x.family=='F022');self.other=next(x for x in self.a.slots.values() if x.family=='F056')
 def tearDown(self):self.x.close();self.tmp.cleanup()
 def prepare(self,s,mode,entity=10,pokemon=11,actor=20,session=21,ball=22):
    return dict(slot=s.slot,generation=1,entity=uid(entity).hex,pokemon=uid(pokemon).hex,now=100,day=6000,planned=110,species=s.species,realm=s.realm,level=s.level,region=s.region,witness=s.witness,mode=mode,capture_actor=uid(actor).hex if mode==CAPTURE else None,capture_session=uid(session).hex if mode==CAPTURE else None,ball_reservation=uid(ball).hex if mode==CAPTURE else None)
 def gates(self,e,s,k,actor=20,session=21):
    g=dict(schema=REGION,scope=self.s.fields(),purpose=k,slot=s.slot,generation=1,actor=uid(actor).hex,session=uid(session).hex,realm=s.realm,characterLevel=s.level,regionalMilestoneLevel=6,observed=99,expires=130,nativeRegionalProofSha='a'*64)
    b=dict(schema=BALL,scope=self.s.fields(),slot=s.slot,generation=1,actor=uid(actor).hex,session=uid(session).hex,reservation=e['ball_reservation'],ballItem='cobblemon:poke_ball',paidBallProofSha='b'*64,unitFingerprint='c'*64,observed=99,expires=130) if e['mode']==CAPTURE else None
    return g,b
 def reserve(self,s,mode,entity=10,pokemon=11,actor=20,session=21,ball=22,mutate=None):
    e=self.prepare(s,mode,entity,pokemon,actor,session,ball);k='SAFE_NATIVE_CAPTURE_PREPARE' if mode==CAPTURE else 'SAFE_NATIVE_SPAWN_PREPARE';g,b=self.gates(e,s,k,actor,session)
    if mutate:b.update(mutate)
    ob=fixture(k,self.s,e,g,b)
    if mode==CAPTURE:return self.x.reserve_capture(s.slot,uid(entity),uid(pokemon),uid(actor),uid(session),uid(ball),100,6000,110,ob)
    return self.x.reserve_spawn(s.slot,uid(entity),uid(pokemon),100,6000,110,ob)
 def test_same_physical_slot_and_global_alias(self):
    self.assertEqual(self.reserve(self.slot,CAPTURE),1)
    with self.assertRaises(Refused):self.reserve(self.slot,ORDINARY,30,31)
    with self.assertRaises(Conflict):self.reserve(self.other,ORDINARY,10,31)
    with self.assertRaises(Conflict):self.reserve(self.other,CAPTURE,30,31,actor=20,session=21,ball=32)
    row=self.x.db.execute('SELECT mode,capture_actor,ball_reservation FROM generations WHERE slot=?',(self.slot.slot,)).fetchone();self.assertEqual(tuple(row),(CAPTURE,uid(20).hex,uid(22).hex))
    with self.assertRaises(sqlite3.IntegrityError):self.x.db.execute('UPDATE generations SET mode=? WHERE slot=?',(ORDINARY,self.slot.slot))
    with self.assertRaises(Refused):self.x.claim_engagement(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),111,True)
 def test_ball_proof_and_old_scope_refused(self):
    with self.assertRaises(Refused):self.reserve(self.slot,CAPTURE,mutate={'ballItem':'minecraft:stone'})
    with self.assertRaises(Refused):self.reserve(self.slot,CAPTURE,mutate={'paidBallProofSha':'0'*64})
    self.assertEqual(self.reserve(self.slot,ORDINARY),1)
    with self.assertRaises(Refused):self.reserve(self.slot,CAPTURE,30,31)
    with self.assertRaises(Refused):self.x.record_terminal(None)
    with self.assertRaises(Refused):self.x.confirm_saved_absence(None)
 def test_fresh_distinct_namespace_and_reopen(self):
    self.reserve(self.slot,CAPTURE);self.x.close()
    self.x=ModePopulation(self.path,self.s,F,self.a,review=fixture('REATTACH_NAMESPACE',self.s,self.ns))
    self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'PENDING')
    with tempfile.TemporaryDirectory() as d:
        with self.assertRaises(Refused):ModePopulation(Path(d),FiftyScope(uid(1),uid(2)),F,self.a,fresh=True,review=True)
    self.assertNotEqual(CaptureStageScope(uid(1),uid(2)).fields(),FiftyScope(uid(1),uid(2)).fields())
if __name__=='__main__':unittest.main()
