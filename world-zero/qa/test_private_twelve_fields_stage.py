import os
from pathlib import Path
from unittest import TestCase

from run_private_twelve_fields_fabric import inspect_stage
from stage_private_twelve_fields_fabric import FIRE,REGIONS,WIN,R,NINE


class TwelveFieldsStage(TestCase):
    def test_exact_distinct_new_regions_and_one_existing_successor(self):
        self.assertEqual(len(REGIONS),10)
        self.assertEqual(set(REGIONS)-NINE.keys(),{R,WIN})
        self.assertEqual(REGIONS[FIRE][0],NINE[FIRE][0])
        self.assertNotEqual(REGIONS[FIRE][1],NINE[FIRE][1])
        self.assertTrue(all(REGIONS[k]==v for k,v in NINE.items() if k!=FIRE))

    def test_dry_cache_immutable_and_reject_nine(self):
        keys=('ORIGINS_TWELVE_DRY','ORIGINS_FABRIC_EXACT_CACHE','ORIGINS_NINE_DRY')
        if not all(os.getenv(k) for k in keys):self.skipTest('exact private staged inputs required')
        stage,cache,old=[Path(os.environ[k]).resolve() for k in keys]
        proof=inspect_stage(stage,cache)
        self.assertEqual(len(proof['signedWitnesses']),58)
        self.assertEqual(len(proof['canonicalPacks']),18)
        self.assertFalse((stage/'eula.txt').exists())
        self.assertTrue(proof['emptyWhitelist'])
        with self.assertRaisesRegex(ValueError,'not an isolated exact'):
            inspect_stage(old,cache)
