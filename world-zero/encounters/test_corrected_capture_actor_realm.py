import unittest
from corrected_capture_actor_gate import canonical_realm
class Realm(unittest.TestCase):
 def test_exact_canonical_source_kind(self):
  for r in ("Articuno","Zapdos","Moltres"):
   self.assertEqual(canonical_realm("origin",r.lower()),r.lower())
   self.assertEqual(canonical_realm("earned",r),r.lower())
   self.assertIsNone(canonical_realm("origin",r))
   self.assertIsNone(canonical_realm("earned",r.lower()))
   self.assertIsNone(canonical_realm("earned",r.upper()))
if __name__=="__main__":unittest.main()
