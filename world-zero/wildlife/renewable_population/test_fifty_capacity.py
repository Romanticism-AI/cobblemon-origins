import os,unittest
from pathlib import Path
from audit_fifty_hunt_capacity import audit
class CapacityTests(unittest.TestCase):
    def test_exact_map_gate_and_economy_capacity(self):
        catalog=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not catalog:self.skipTest('exact Stage II catalog required')
        result=audit(Path(__file__).with_name('fifty_slots_candidate.json'),Path(catalog).read_bytes())
        self.assertEqual(len(result['levels']),21);self.assertEqual(len(result['rare']),50)
        self.assertTrue(all(v['eligibleSharedBeds']>0 for v in result['levels']))
        self.assertEqual({(v['realm'],v['characterLevel']) for v in result['levels'] if v['eligibleSharedBeds']==2},{('Zapdos',7),('Moltres',4)})
        for v in result['levels']:
            lo,mid,hi=v['models'];self.assertGreater(lo['lowWinsPerHourShared'],mid['lowWinsPerHourShared']);self.assertGreater(mid['lowWinsPerHourShared'],hi['lowWinsPerHourShared']);self.assertGreater(mid['perPlayerMinutesAtLowerCapacity']['8'],mid['perPlayerMinutesAtLowerCapacity']['1'])
        self.assertFalse(result['ratesApproved']);self.assertFalse(result['nativeObserved'])
if __name__=='__main__':unittest.main()
