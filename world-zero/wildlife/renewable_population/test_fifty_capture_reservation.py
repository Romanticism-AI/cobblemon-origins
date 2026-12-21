import os,tempfile,unittest,hmac
from pathlib import Path
from dataclasses import replace
import test_fifty_capture_artifact as fixtures
from test_fifty_capture_artifact import Approved,u
from fifty_capture_artifact import CaptureStorage
from capture_generation_scope import *
from fifty_capture_reservation import _Reservations,Reservation,Authority,open_live
from cadence import Refused,Conflict
from test_capture_generation_scope import F,N,R,K,fixture
class Review(Authority):
    def review_mode(self,r):return len(r.modeWitness)==64
    def review_paid_callback(self,r,event):return event=='a'*64
    def review_stopped_artifact(self,r,event,s):return event==s.paid_capture_proof=='a'*64
    def review_restart(self,r,event,witness,restart):return restart=='d'*64 and witness['location']=='PARTY'
class Tests(unittest.TestCase):
    setup=fixtures.Tests.setup
    wire=fixtures.Tests.wire
    def test_exact_paid_capture_stored_once(self):
        cat=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not cat:self.skipTest('exact catalog required')
        storage=CaptureStorage(Path(cat).read_bytes(),Approved());scope=CaptureStageScope(u(1),u(2));a=CaptureModeAuthority(F,N,R,K)
        with tempfile.TemporaryDirectory() as d,tempfile.TemporaryDirectory() as exported:
            base=Path(exported);s=replace(self.setup(base,species='cobblemon:sneasel'),family='F022',realm='Articuno');manifest,tag=self.wire(s)
            ns=dict(slots=sorted(a.slots),candidateRates=POLICY,namespace=NAME);x=ModePopulation(Path(d),scope,F,a,fresh=True,review=fixture('FRESH_NAMESPACE',scope,ns));self.addCleanup(x.close)
            slot=next(x for x in a.slots.values() if x.family=='F022');e=dict(slot=slot.slot,generation=1,entity=u(8).hex,pokemon=u(6).hex,now=100,day=6000,planned=110,species=slot.species,realm=slot.realm,level=slot.level,region=slot.region,witness=slot.witness,mode=CAPTURE,capture_actor=u(5).hex,capture_session=u(9).hex,ball_reservation=u(3).hex)
            g=dict(schema=REGION,scope=scope.fields(),purpose='SAFE_NATIVE_CAPTURE_PREPARE',slot=slot.slot,generation=1,actor=u(5).hex,session=u(9).hex,realm=slot.realm,characterLevel=slot.level,regionalMilestoneLevel=6,observed=99,expires=130,nativeRegionalProofSha='a'*64)
            b=dict(schema=BALL,scope=scope.fields(),slot=slot.slot,generation=1,actor=u(5).hex,session=u(9).hex,reservation=u(3).hex,ballItem='cobblemon:poke_ball',paidBallProofSha='b'*64,unitFingerprint='c'*64,observed=99,expires=130)
            x.reserve_capture(slot.slot,u(8),u(6),u(5),u(9),u(3),100,6000,110,fixture('SAFE_NATIVE_CAPTURE_PREPARE',scope,e,g,b));ctx=x._context(x._slot(x.db,slot.slot),110,event_tick=110);x.bind_spawn(slot.slot,1,u(8),u(6),110,110,fixture('EXACT_NATIVE_ADD_AND_LOAD',scope,ctx));w=x.capture_mode_witness(slot.slot,1)
            r=Reservation(scope,u(3),slot.slot,1,u(5),u(9),u(8),u(6),'F022','cobblemon:sneasel','Articuno','b'*64,w['witness'],100)
            j=_Reservations(Path(d)/'capture.sqlite',x,Review(),storage)
            try:
                with self.assertRaises(PermissionError):open_live()
                with self.assertRaises(Refused):j.reserve(replace(r,modeWitness='f'*64))
                self.assertEqual(j.reserve(r),'RESERVED');self.assertEqual(j.reserve(r),'RESERVED')
                with self.assertRaises(Refused):j.reserve(replace(r,reservation=u(10)))
                with self.assertRaises(Refused):j.seal(r,s,base,manifest,tag,fixtures.KEY)
                self.assertEqual(j.paid(r,'a'*64),'NATIVE_PAID');self.assertEqual(j.paid(r,'a'*64),'NATIVE_PAID')
                proof=j.seal(r,s,base,manifest,tag,fixtures.KEY);self.assertEqual(proof['location'],'PARTY')
                with self.assertRaises(Refused):j.verify_restart(r,'f'*64)
                result=j.verify_restart(r,'d'*64);self.assertFalse(result.ordinaryLootGranted)
                # The separate signed shared-slot outcome still needs genuine terminal+world absence.
                self.assertEqual(x.snapshot(slot.slot)['state'],'BOUND')
            finally:j.close()
            j=_Reservations(Path(d)/'capture.sqlite',x,Review(),storage)
            try:self.assertEqual(j.verify_restart(r,'d'*64),result);self.assertEqual(j.paid(r,'a'*64),'VERIFIED')
            finally:j.close()
if __name__=='__main__':unittest.main()
