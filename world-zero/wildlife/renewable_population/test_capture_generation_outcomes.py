"""Synthetic signed mode-v2 state transitions; no actual native capture or mount."""
import tempfile,unittest,hmac
from pathlib import Path
import test_capture_generation_scope as fixtures
from capture_generation_scope import *
from test_cadence import uid
KEYS=(b'o'*32,b'c'*32,b's'*32)
class Cases(unittest.TestCase):
    prepare=fixtures.Test.prepare;gates=fixtures.Test.gates;reserve=fixtures.Test.reserve
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name);self.s=CaptureStageScope(uid(1),uid(2));self.a=CaptureModeAuthority(fixtures.F,fixtures.N,fixtures.R,fixtures.K);ns=dict(slots=sorted(self.a.slots),candidateRates=POLICY,namespace=NAME)
        self.x=ModePopulation(self.path,self.s,fixtures.F,self.a,fresh=True,review=fixtures.fixture('FRESH_NAMESPACE',self.s,ns),outcomes=ModeOutcomeAuthority(*KEYS));self.slot=next(x for x in self.a.slots.values() if x.family=='F022');self.other=next(x for x in self.a.slots.values() if x.family=='F056')
    def tearDown(self):self.x.close();self.tmp.cleanup()
    def signed(self,k,fields,key):return OutcomeEnvelope(hmac.digest(key,canonical([OUTCOME,k,self.s.fields(),fields]),'sha256'))
    def ctx(self,now,**extra):
        r=self.x._slot(self.x.db,self.slot.slot);return self.x._context(r,now,**extra)
    def test_failed_capture_cannot_award_or_release_on_timer(self):
        self.reserve(self.slot,CAPTURE);fields=self.ctx(110,event_tick=110);self.x.bind_spawn(self.slot.slot,1,uid(10),uid(11),110,110,fixtures.fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,fields))
        ctx=self.ctx(115,event_tick=115,reason='NATIVE_CAPTURE_FAILED',actor=uid(20).hex,session=uid(21).hex,paidBallProofSha='b'*64,actualFailureProofSha='d'*64,releasedOriginalIdleProof='e'*64)
        with self.assertRaises(Refused):self.x.capture_failed(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,'d'*64,'e'*64,self.signed('EXACT_NATIVE_CAPTURE_FAILED',ctx,KEYS[0]))
        serial=self.x.capture_failed(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,'d'*64,'e'*64,self.signed('EXACT_NATIVE_CAPTURE_FAILED',ctx,KEYS[1]));self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'TERMINAL')
        with self.assertRaises(Refused):self.x.confirm_capture_absence(self.slot.slot,1,uid(10),uid(11),121,120,'a'*64,'b'*64,'c'*64,True)
        fields=self.ctx(121,saved_tick=120,reason='NATIVE_CAPTURE_FAILED',terminal_serial=serial,noOwnedStorageProof='a'*64,actualNativeRemovalProof='b'*64,savedAbsenceProof='c'*64)
        proof=self.signed('NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE',fields,KEYS[2])
        with self.assertRaises(Refused):self.x.confirm_failed_capture_absence(self.slot.slot,1,uid(10),uid(11),121,120,'a'*64,'b'*64,'c'*64,proof)
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'TERMINAL')
    def test_capture_terminal_only_after_real_shaped_paid_original(self):
        self.reserve(self.slot,CAPTURE)
        with self.assertRaises(Refused):self.x.capture_mode_witness(self.slot.slot,1)
        ctx=self.ctx(110,event_tick=110);self.x.bind_spawn(self.slot.slot,1,uid(10),uid(11),110,110,fixtures.fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,ctx))
        p=self.x.capture_mode_witness(self.slot.slot,1);self.assertEqual(p['actor'],uid(20).hex);self.assertEqual(p['paidBallProofSha'],'b'*64)
        self.assertEqual(p['ballReservation'],uid(22).hex)
        with self.assertRaises(Refused):self.x.claim_engagement(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),111,True)
        ctx=self.ctx(115,event_tick=115,reason='NATIVE_CAPTURE',actor=uid(20).hex,session=uid(21).hex,paidBallProofSha='b'*64,captureCallbackProofSha='d'*64)
        signed=self.signed('EXACT_NATIVE_CAPTURE_TERMINAL',ctx,KEYS[1])
        with self.assertRaises(Refused):self.x.capture_terminal(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,'d'*64,self.signed('EXACT_NATIVE_CAPTURE_TERMINAL',ctx,KEYS[0]))
        serial=self.x.capture_terminal(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,'d'*64,signed)
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'TERMINAL')
        with self.assertRaises(Refused):self.x.confirm_saved_absence(self.slot.slot,1,uid(10),uid(11),120,120,True)
        fields=self.ctx(121,saved_tick=120,reason='NATIVE_CAPTURE',terminal_serial=serial,ownedStorageProof='e'*64,nativeRestartProof='f'*64,savedAbsenceProof='a'*64)
        proof=self.signed('NATIVE_CAPTURE_SAVE_ABSENCE',fields,KEYS[2])
        with self.assertRaises(Refused):self.x.confirm_capture_absence(self.slot.slot,1,uid(10),uid(11),121,120,'e'*64,'f'*64,'a'*64,proof)
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'TERMINAL');self.assertEqual(self.x.db.execute('SELECT count(*) FROM aliases').fetchone()[0],2)
        self.assertEqual(self.x.db.execute('SELECT mode,terminal_kind FROM generations').fetchone()[:],(CAPTURE,'NATIVE_CAPTURE'))
        with self.assertRaises(Refused):self.x.confirm_capture_absence(self.slot.slot,1,uid(10),uid(11),121,120,'e'*64,'f'*64,'a'*64,proof)
if __name__=='__main__':unittest.main()
