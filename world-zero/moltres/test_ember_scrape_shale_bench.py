"""Private terrain authoring checks; no game or fixture instantiation."""
from pathlib import Path
import os
import tempfile
import unittest

from ember_scrape_shale_bench import plan, SITE, PIECES

class BenchTest(unittest.TestCase):
    def test_pin_rejects_other_archive_before_geometry_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            wrong=Path(tmp)/'different.zip'
            wrong.write_bytes(b'not the reviewed archive')
            with self.assertRaisesRegex(ValueError, 'Unreviewed'):
                plan(wrong,wrong,wrong)

    @unittest.skipUnless(os.getenv('ORIGINS_REVIEWED_HOSTED') and os.getenv('ORIGINS_EMBER_HUNTS'),
                         'requires pinned hosted rehearsal and hunt source paths')
    def test_exact_additive_deterministic_pocket(self):
        archive=Path(os.environ['ORIGINS_REVIEWED_HOSTED'])
        hunt=Path(os.environ['ORIGINS_EMBER_HUNTS'])
        args=archive,hunt/'Ashford-Ember-Scrape-Sparse-Job.json',hunt/'Ashford-Ember-Scrape-Proof.json'
        raw,geometry,r=plan(*args)
        self.assertEqual((raw,geometry,r),plan(*args))
        self.assertEqual(r['foot_center'],SITE)
        self.assertGreater(r['minimum_horizontal_distance_sq_from_signs'],16)
        self.assertEqual(len(r['footprint_cells']),9)
        self.assertEqual(r['column_clearance'],3)
        self.assertEqual(len(r['added']),len(PIECES))
        self.assertEqual(r['removed_or_replaced'],0)
        for lane in r['independent_dry_retreats'].values():
            self.assertTrue(lane['other_lane_blocked'])
            self.assertEqual(len(lane['outbound']),len(lane['return']))
        self.assertFalse(r['default_world_modified'])
        self.assertFalse(r['spawns_or_ai_enabled'])
        self.assertNotIn('native_mojang_anvil_decoded',r)

if __name__=='__main__':
    unittest.main()
