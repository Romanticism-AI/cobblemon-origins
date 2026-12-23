import json,os,unittest
from pathlib import Path
from corrected_ecology_all_level_successor_review import E,build
P=E/'Dec23-Ecology-All-Levels-Equal-Capacity-OFF.json'
class Review(unittest.TestCase):
 def test_all_realm_levels_equal_capacity_only_off(self):
  r=json.loads(P.read_bytes());s=r['selectedSeats'];self.assertEqual(len(s),51);self.assertEqual(len({x['physicalSeat'] for x in s}),51)
  self.assertTrue(r['allRealmLevels1To10ReviewCovered'])
  for q in r['revised'].values():self.assertEqual(q['seats'],17);self.assertEqual(q['levels'],list(range(1,11)));self.assertEqual(q['band'],{'early':6,'mid':6,'late':5})
  self.assertFalse(r['nativePopulationActivated']);self.assertFalse(r['nativeAdmissionAuthorityApproved']);self.assertFalse(r['all90NativePlayable'])
  a=r['change']['replacementReviewSeat'];self.assertEqual((a['family'],a['level'],a['actualReciprocalWithdrawalSteps']),('F015',9,[10,19]));self.assertTrue(a['singleNormalEntrance']);self.assertFalse(a['secondIndependentExit']);self.assertFalse(a['nativeAggressionApproved'])
 def test_exact_registry_rebuild(self):
  p=os.environ.get('ORIGINS_STAGEII_CATALOG')
  if not p:self.skipTest('external exact registry not available')
  self.assertEqual(build(Path(p)),json.loads(P.read_bytes()))
if __name__=='__main__':unittest.main()
