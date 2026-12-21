import os,unittest,tempfile
from pathlib import Path
import audit_current_regional_cook_geometry as a
import compose_expanded_current_cook_review as m
from stormfern_usable_repair_reserve import read

class Water(unittest.TestCase):
    def test_dry_source_never_guesses_water_state(self):
        self.assertFalse(a.truth('if',a.WATER,'minecraft:air'))
        self.assertTrue(a.truth('unless',a.WATER,'minecraft:stone'))
        self.assertIsNone(a.truth('if',a.WATER,None))
        with self.assertRaises(ValueError):a.truth('if',a.WATER,'minecraft:water')

class ExactReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        keys=('EXPANDED','REVIEW','RUNTIME','CANONICAL','HABITATS','PROGRESSION','V1','V2')
        if not all(os.getenv('ORIGINS_COOK_EXPANDED_'+k) for k in keys):raise unittest.SkipTest('eight exact archived inputs required')
        cls.paths=tuple(Path(os.environ['ORIGINS_COOK_EXPANDED_'+k]) for k in keys)
        cls.raw,cls.proof=m.build(*cls.paths[:7]);cls.files=read(cls.raw,m.current.c.sha(cls.raw))

    def test_opaque_source_and_candidate_are_not_mounted(self):
        self.assertEqual(m.current.c.sha(self.raw),'268a7fe2937d8e5a9e93abfe2bd4a2fdd254084b6b9d7c1e66f2597adaadba6c')
        self.assertEqual(self.files['SOURCE_REVIEW/ORIGINS-Expanded-Three-Realm-OFF.zip'],self.paths[0].read_bytes())
        self.assertEqual(self.files['OPTIONAL_REVIEW/current-regional-cook-29-OFF.zip'],self.paths[1].read_bytes())
        self.assertFalse(any('/datapacks/' in name or name.endswith('level.dat') for name in self.files))
        self.assertEqual(len(self.proof['expandedCurrentPacks']),18);self.assertEqual(self.proof['optionalReviewPacksNotMounted'],29)
        self.assertFalse(self.proof['mountAuthorized']);self.assertFalse(self.proof['runtimeActivated'])

    def test_both_exact_maps_preserve_all_fixed_conditions(self):
        for g in self.paths[6:]:
            proof=a.audit(self.paths[1],*self.paths[3:6],g)
            self.assertEqual(proof['status'],{'EXACT':1482});self.assertEqual(proof['fixedOccurrences'],1983)
            self.assertEqual(len(proof['dryWaterStateWitnesses']),5);self.assertEqual(proof['relativeOccurrences'],22)
            self.assertTrue(proof['allFixedTruthPreserved']);self.assertFalse(proof['dynamicMaterializedStateVerified'])

    def test_v2_is_not_silently_substituted_for_preferred_v1(self):
        with self.assertRaises(ValueError):m.build(*self.paths[:6],self.paths[7])

if __name__=='__main__':unittest.main()
