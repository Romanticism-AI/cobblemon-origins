"""Actual source spool drain ordering, stale ACK handling, held bad record."""
import unittest
from mode_v2_drain import drain_ready
import test_mode_v2_worker as fixture
from capture_generation_scope import ORDINARY
from mode_v2_worker import P,B
class Cases(unittest.TestCase):
    def test_actual_already_acknowledged_p_not_reapplied_after_bound(self):
        t=fixture.Cases();t.setUp()
        try:
            p,_=t.prep_apply(t.slot,ORDINARY,10,11,20,21)
            b,_=t.bind(t.slot,110)
            e=t.prepare(t.other,ORDINARY,30,31,40,41);e['now']=111;e['planned']=121
            g,_=t.gates(e,t.other,P,40,41);g['observed']=111;g['expires']=131
            r=t.put(P,e,g)
            d=drain_ready(t.w);self.assertEqual(d['applied'],((r.serial,'DURABLY_COMMITTED'),));self.assertFalse(d['held'])
            self.assertEqual(drain_ready(t.w)['applied'],())
            self.assertEqual(t.x.snapshot(t.slot.slot)['state'],'BOUND')
            # Corrupt exact historical ACK; new source remains independent.
            ack=t.spool/(p.serial+'.ack');ack.write_bytes(b'bad')
            d=drain_ready(t.w);self.assertTrue(any(x[0]==p.serial for x in d['held']))
        finally:t.tearDown()
if __name__=='__main__':unittest.main()
