"""Exact independent durable native control publisher checks."""
import hmac,unittest,json
from mode_v2_native_control import *
import test_mode_v2_worker as fixture
from test_cadence import uid
class NativeControl(unittest.TestCase):
    def test_actual_available_and_bound_slot_views(self):
        t=fixture.Cases();t.setUp()
        try:
            a=signed_slot_view(t.x,t.slot.slot,ORDINARY,'NEXT',100,120,6000,b'd'*32)
            self.assertEqual(hmac.digest(b'd'*32,a.payload,'sha256'),a.tag)
            fields=json.loads(a.payload)[1];self.assertEqual(fields['generation'],1);self.assertIsNone(fields['entity'])
            sc=t.s.fields();sc.pop('modeSchema');stage=dict(scope=sc,rootPathSha='a'*64,rootDevice='1',rootInode='2',orderedEnabled=['vanilla'],issuedTick=90,expiresTick=120)
            raw=canonical(['ORIGINS-STAGE33-EXACT-NATIVE-REGISTRY-REVIEW-V1',stage]);tag=hmac.digest(b'x'*32,raw,'sha256')
            epoch=signed_control_epoch(t.x,uid(3),1,100,120,raw,tag,b'x'*32,b'e'*32)
            self.assertEqual(epoch.tag,hmac.digest(b'e'*32,epoch.payload,'sha256'))
            self.assertEqual(json.loads(epoch.payload)[-1],'NO_HISTORICAL_OR_PILOT')

            p,e=t.prep_apply(t.slot,ORDINARY,10,11,20,21)
            from cadence import Refused
            with self.assertRaises(Refused):signed_slot_view(t.x,t.slot.slot,CAPTURE,'NEXT',100,120,6000,b'd'*32)
            b,be=t.bind(t.slot,110)
            z=signed_slot_view(t.x,t.slot.slot,ORDINARY,'BOUND',110,130,6000,b'd'*32)
            self.assertEqual(json.loads(z.payload)[1]['boundSerial'],b.serial)
            with self.assertRaises(Refused):signed_slot_view(t.x,t.slot.slot,CAPTURE,'BOUND',110,130,6000,b'd'*32)
        finally:t.tearDown()
if __name__=='__main__':unittest.main()
