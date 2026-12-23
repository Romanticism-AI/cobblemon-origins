"""Detached regression on actual native raw readback review, not a spawn test."""
import json,unittest
from collections import Counter
from pathlib import Path
from corrected_ecology_balance_review import W,E,MAP,DESC,POLICY,BUDGET,MAPS,balanced_review,future_balanced_review,sh
P=E/'Dec23-Ecology-Balanced-72-and-Conditional-Habitats-OFF.json'
class Test(unittest.TestCase):
 def setUp(self):self.v=json.loads(P.read_text());self.rows=self.v['rows'];self.later=self.v['laterHabitatReview']
 def test_native_scope_and_unchanged_72(self):
  v=self.v;self.assertEqual(sh(E/'Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json'),POLICY)
  self.assertEqual((v['woodlandArchive'],v['descendantArchive'],v['signedPopulationPolicySha']),(MAP,DESC,POLICY));self.assertEqual(len(self.rows),72)
  self.assertEqual(Counter(r['realm'] for r in self.rows),{r:24 for r in MAPS});self.assertEqual(len({tuple(r['bed']) for r in self.rows}),72);self.assertEqual(len({r['slot'] for r in self.rows}),72)
  self.assertTrue(all(r['onePhysicalBedOneEntity'] and r['reviewedInsertionChunkCount']>0 for r in self.rows));self.assertFalse(any(v[k] for k in ('nativeActivation','ratesApproved','stage33AuthorityRepinned','signedPopulationPolicyChanged','all90NativePlayable')));self.assertEqual(v['newRuntimeEntitiesAuthorized'],0)
 def test_exact_ground_not_flight_or_relocated_role(self):
  for r in self.rows:
   for c in r['proposedAlternates']:
    self.assertEqual((c['canonical']['family'],c['canonical']['realm'],int(c['canonical']['level'])),(c['family'],r['realm'],c['level']))
    if c['disposition']=='GROUND_STATIC_REVIEW_OFF':
     self.assertTrue(c['declaredGround'] and not c['declaredFlight'] and c['woodlandGeometry']['fit'] and c['descendantGeometry']['fit'] and c['rawBodyMarginFloorObserverRayRetained'] and all(c['requiredLocalCues'].values()))
     self.assertFalse(c['nativeActivation'])
  self.assertEqual({r:x['preferredGroundBeds'] for r,x in self.v['oldStaticGroundPolicy'].items()},{'Articuno':12,'Zapdos':11,'Moltres':17})
  self.assertEqual({r:x['preferredGroundBeds'] for r,x in self.v['revisedPreferredGroundReview'].items()},{'Articuno':17,'Zapdos':22,'Moltres':24})
  self.assertNotIn('Warrior',self.v['revisedPreferredGroundReview']['Articuno']['roles'])
  self.assertNotIn('Hunter',self.v['revisedPreferredGroundReview']['Zapdos']['roles'])
  self.assertGreater(self.v['revisedPreferredGroundReview']['Zapdos']['roles']['Guardian'],0);self.assertGreater(self.v['revisedPreferredGroundReview']['Moltres']['roles']['Guardian'],0)
 def test_later_shapes_and_exclusive_pools(self):
  self.assertEqual(len(self.later),24);self.assertTrue(all(r['actualDescendantRawRetained'] and r['actualDescendantSampledRay'] and r['oneSeatOneEntity'] and not r['nativeActivation'] for r in self.later))
  self.assertEqual({r['family'] for r in self.later if r['reviewDisposition']=='HELD_HOVER_VOLUME_OFF'},{'F058'})
  a={r['family']:r for r in self.later if r['canonical']['realm']=='Articuno'};self.assertTrue(a['F016']['actualSeparateDryLandingRetained'] and a['F088']['actualSeparateDryLandingRetained'])
  self.assertEqual(a['F020']['physicalSeat'],a['F021']['physicalSeat'])
  self.assertEqual(len({a[x]['physicalSeat'] for x in ('F009','F017','F025','F026')}),1)
 def test_equal_budget_and_future_distinct_roles_no_addition(self):
  dry=balanced_review(self.rows);future=future_balanced_review(self.rows,self.later)
  self.assertEqual(dry,self.v['balancedReviewCapacity']);self.assertEqual(future,self.v['futureConditionalBalancedReview'])
  for rows in (dry['selectedSites'],future['selectedSeats']):
   self.assertEqual(len(rows),51);self.assertFalse(any(r['nativeActivation'] for r in rows))
   for realm in MAPS:self.assertEqual(Counter(r['band'] for r in rows if r['realm']==realm),BUDGET)
  self.assertEqual(len({r['physicalSeat'] for r in future['selectedSeats']}),51)
  self.assertTrue(all(set(roles)=={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'} for roles in future['rolesByRealm'].values()))
  self.assertEqual(future['levelsByRealm']['Moltres'],list(range(1,11)))
  self.assertNotIn(9,future['levelsByRealm']['Articuno']);self.assertNotIn(9,future['levelsByRealm']['Zapdos']);self.assertNotIn(10,future['levelsByRealm']['Zapdos'])
  self.assertTrue(future['replacesNotAddsToWoodlandBudget'])
  with self.assertRaises(ValueError):balanced_review([r for r in self.rows if r['realm']!='Articuno'])
if __name__=='__main__':unittest.main()
