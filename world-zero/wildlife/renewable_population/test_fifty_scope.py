"""Synthetic independently keyed fixture only; no native host or signer."""
import tempfile,unittest,hmac,json
from pathlib import Path
from cadence import Scope,RenewablePopulation,Refused
from fifty_scope import *
from test_cadence import uid,FixtureAuthority,POLICY as OLD_PATH
F=Path(__file__).with_name('fifty_slots_candidate.json')
N=b'n'*32;R=b'r'*32
def fixture(k,s,e,g=None):
    raw=canonical(g) if g else None
    tag=hmac.digest(R,raw,'sha256') if raw else None
    return NativeEnvelope(hmac.digest(N,canonical([DOMAIN,k,s.fields(),e,sha256(raw).hexdigest() if raw else None]),'sha256'),raw,tag)
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name);self.s=FiftyScope(uid(1),uid(2))
    self.a=FiftyAuthority(F,N,R);self.namespace=dict(slots=sorted(self.a.slots),candidateRates=POLICY,namespace=NAME)
    self.x=FiftyPopulation(self.path,self.s,F,self.a,fresh=True,review=fixture('FRESH_NAMESPACE',self.s,self.namespace))
    self.slot=next(s for s in self.a.slots.values() if s.family=='F022')
    self.e=dict(slot=self.slot.slot,generation=1,entity=uid(10).hex,pokemon=uid(11).hex,now=100,day=6000,planned=110,species=self.slot.species,realm=self.slot.realm,level=self.slot.level,region=self.slot.region,witness=self.slot.witness)
 def tearDown(self):self.x.close();self.tmp.cleanup()
 def gate(self,k,e,**changes):
    return dict(schema=MILESTONE,scope=self.s.fields(),purpose=k,slot=e['slot'],generation=e['generation'],actor=uid(20).hex,session=uid(21).hex,realm=self.slot.realm,characterLevel=self.slot.level,regionalMilestoneLevel=6,observed=99,expires=130,nativeRegionalProofSha='a'*64,**{})|changes
 def reserve(self,g):
    k='SAFE_NATIVE_SPAWN_PREPARE'
    return self.x.reserve_spawn(self.slot.slot,uid(10),uid(11),100,6000,110,fixture(k,self.s,self.e,g))
 def test_namespace_and_gate(self):
    self.assertEqual(len(self.x.policy),50)
    for change in (dict(regionalMilestoneLevel=3),dict(realm='Moltres'),dict(characterLevel=1),dict(expires=99),dict(actor=uid(10).hex)):
        with self.assertRaises(Refused):self.reserve(self.gate('SAFE_NATIVE_SPAWN_PREPARE',self.e,**change))
    with self.assertRaises(Refused):self.reserve(None)
    k='SAFE_NATIVE_SPAWN_PREPARE';g=self.gate(k,self.e);signed=fixture(k,self.s,self.e,g);ack=self.a.review(k,self.s,self.e,signed)
    self.assertIsNone(self.x.pending_spawn_witness(self.e,signed,ack.serial,now=100))
    self.assertEqual(self.reserve(g),1)
    self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'PENDING')
    self.assertEqual(self.x.pending_spawn_witness(self.e,signed,ack.serial,now=110)['prepareSerial'],ack.serial)
    self.assertIsNone(self.x.pending_spawn_witness(self.e,signed,ack.serial,now=111))
    self.assertIsNone(self.x.pending_spawn_witness(self.e,signed,'a'*64,now=110))
 def test_cross_stage_and_legacy_scope_refused(self):
    with self.assertRaises(Refused):FiftyScope(uid(1),uid(2),stage='f'*64).fields()
    with tempfile.TemporaryDirectory() as d:
        with self.assertRaises(Refused):FiftyPopulation(Path(d),Scope(uid(1),uid(2)),F,self.a,fresh=True,review=True)
        with self.assertRaises(Refused):RenewablePopulation(Path(d),self.s,OLD_PATH,FixtureAuthority(),fresh=True,review=True)
    with self.assertRaises(Refused):FiftyPopulation(self.path,self.s,F,self.a,fresh=True,review=fixture('FRESH_NAMESPACE',self.s,self.namespace))
 def test_exact_reopen_and_no_legacy_migration(self):
    self.reserve(self.gate('SAFE_NATIVE_SPAWN_PREPARE',self.e))
    self.x.close()
    self.x=FiftyPopulation(self.path,self.s,F,self.a,review=fixture('REATTACH_NAMESPACE',self.s,self.namespace))
    self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'PENDING')
    with tempfile.TemporaryDirectory() as d:
        legacy=RenewablePopulation(Path(d),Scope(uid(1),uid(2)),OLD_PATH,FixtureAuthority(),fresh=True,review=True)
        legacy.close()
        with self.assertRaises(Refused):FiftyPopulation(Path(d),self.s,F,self.a,fresh=True,review=fixture('FRESH_NAMESPACE',self.s,self.namespace))
 def test_old_or_mutated_receipt_refused(self):
    from test_native_receipt import fixture as old
    k='SAFE_NATIVE_SPAWN_PREPARE'
    native=fixture(k,self.s,self.e,self.gate(k,self.e))
    with self.assertRaises(Refused):self.x.reserve_spawn(self.slot.slot,uid(10),uid(11),100,6000,110,old(k,Scope(uid(1),uid(2)),self.e))
    with self.assertRaises(Refused):self.x.reserve_spawn(self.slot.slot,uid(10),uid(11),100,6000,110,NativeEnvelope(native.native_tag,native.regional_gate,b'x'*32))
 def test_second_engagement_requires_exact_independent_gate(self):
    self.reserve(self.gate('SAFE_NATIVE_SPAWN_PREPARE',self.e))
    context={k:self.e[k] for k in ('slot','generation','entity','pokemon','species','realm','level','region','witness')};context.update(now=110,family=self.slot.family,event_tick=110)
    self.x.bind_spawn(self.slot.slot,1,uid(10),uid(11),110,110,fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,context))
    k='FIRST_NATIVE_ENGAGEMENT';context.pop('event_tick');context.update(now=111,actor=uid(20).hex,session=uid(21).hex)
    with self.assertRaises(Refused):self.x.claim_engagement(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),111,fixture(k,self.s,context,self.gate(k,context,actor=uid(30).hex)))
    signed=fixture(k,self.s,context,self.gate(k,context));ack=self.a.review(k,self.s,context,signed)
    self.assertIsNone(self.x.engagement_witness(context,signed,ack.serial))
    self.x.claim_engagement(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),111,signed)
    self.assertEqual(self.x.snapshot(self.slot.slot)['engage'],'RESERVED')
    self.assertEqual(self.x.engagement_witness(context,signed,ack.serial)['state'],'RESERVED')
    self.assertIsNone(self.x.engagement_witness(context,signed,'a'*64))
    start=dict(context,now=112,event_tick=112,battle=uid(22).hex)
    self.x.begin_battle(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),112,112,fixture('ACTUAL_NATIVE_BATTLE_ACCEPTED',self.s,start))
    self.assertIsNone(self.x.engagement_witness(context,signed,ack.serial))
    self.assertIsNone(self.x.engagement_witness(context,signed,ack.serial,native_battle=uid(99)))
    self.assertEqual(self.x.engagement_witness(context,signed,ack.serial,native_battle=uid(22))['state'],'BATTLE')
if __name__=='__main__':unittest.main()
