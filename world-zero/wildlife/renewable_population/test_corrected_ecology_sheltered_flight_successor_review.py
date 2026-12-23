import json,os,unittest
from pathlib import Path
from corrected_ecology_sheltered_flight_successor_review import E,build
P=E/'Dec23-Ecology-Sheltered-Flight-Equal-Capacity-OFF.json'
class FinalReview(unittest.TestCase):
 def test_equal_capacity_and_late_roles(self):
  r=json.loads(P.read_bytes());seats=r['selectedSeats']
  self.assertEqual(len(seats),51);self.assertEqual(len({x['physicalSeat'] for x in seats}),51)
  self.assertEqual(r['revised']['Zapdos']['lateRoles'],{'Rogue':1,'Guardian':1,'Warrior':1,'Mage':1,'Hunter':1})
  self.assertEqual(r['revised']['Zapdos']['levels'],list(range(1,11)));self.assertFalse(r['nativePopulationActivated']);self.assertFalse(r['nativeAdmissionAuthorityApproved'])
  q=r['change']['replacementReviewSeat'];self.assertEqual((q['family'],q['actualReciprocalWithdrawalSteps']),('F040',[12,9]))
  self.assertTrue(q['separateFromF034AndF041'])
 def test_exact_registry_independent_source_rebuild(self):
  p=os.environ.get('ORIGINS_STAGEII_CATALOG')
  if not p:self.skipTest('external exact registry not available')
  self.assertEqual(build(Path(p)),json.loads(P.read_bytes()))
if __name__=='__main__':unittest.main()
