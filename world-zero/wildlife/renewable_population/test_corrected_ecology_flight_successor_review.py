import json,os,unittest
from pathlib import Path
from corrected_ecology_flight_successor_review import E,build
P=E/'Dec23-Ecology-Flight-Equal-Capacity-Successor-OFF.json'
class Review(unittest.TestCase):
 def test_same_capacity_full_zapdos_and_off(self):
  r=json.loads(P.read_bytes())
  self.assertEqual(len(r['selectedSeats']),51)
  self.assertEqual(len({x['physicalSeat'] for x in r['selectedSeats']}),51)
  self.assertEqual(r['revised']['Zapdos']['levels'],list(range(1,11)))
  self.assertEqual(r['revised']['Zapdos']['earlyRoles']['Priest'],3)
  for realm in ('Articuno','Moltres'):
   self.assertEqual(r['prior'][realm],r['revised'][realm])
  self.assertTrue(all(v['seats']==17 and v['band']=={'early':6,'mid':6,'late':5} for v in r['revised'].values()))
  self.assertFalse(r['nativePopulationActivated']);self.assertFalse(r['signedPopulationPolicyChanged'])
 def test_one_water_alternative_and_no_live_seat(self):
  r=json.loads(P.read_bytes());wet=next(v for v in r['selectedSeats'] if v['family']=='F005')
  self.assertEqual((wet['alternativeSameSeat']['family'],wet['alternativeSameSeat']['physicalSeat']),('F088',wet['physicalSeat']))
  self.assertFalse(wet['actualNativeWaterBehaviorApproved'])
  self.assertTrue(all(not v['nativeActivation'] for v in r['selectedSeats']))
 def test_exact_external_registry_rebuild(self):
  p=os.environ.get('ORIGINS_STAGEII_CATALOG')
  if not p:self.skipTest('external exact registry not available')
  self.assertEqual(build(Path(p)),json.loads(P.read_bytes()))
if __name__=='__main__':unittest.main()
