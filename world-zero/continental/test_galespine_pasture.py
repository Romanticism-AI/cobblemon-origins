"""Exact Galespine field width, relief and preserve-all footprint checks."""
import gzip
from pathlib import Path
import sys
import unittest

import galespine_pasture as a
import moraine_approach as packed


class GalespineAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mask=gzip.decompress(Path(MASK).read_bytes())
        cls.job,cls.proof=a.verify(cls.mask,Path(PRIOR) if PRIOR else None)
        cls.old,cls.water,cls.new,cls.lanes=a.ground()

    def test_natural_field_has_real_width_relief_and_alternate_egress(self):
        p=self.proof
        self.assertGreaterEqual(p['exact_span_blocks'],160)
        self.assertGreater(p['foot_steps_across_new_surface'],180)
        self.assertGreater(p['exact_new_reachable_columns'],17_000)
        self.assertGreater(len(p['candidate_habitat_ground']),325)
        self.assertLess(p['core_to_north_road_steps_with_south_cut'],155)
        self.assertTrue(p['verified_contacts_dry_with_prior_preview'])
        tops={}
        for x,y,z in self.new:tops[x,z]=max(y,tops.get((x,z),y))
        self.assertGreater(max(tops.values())-min(tops.values()),14)

    def test_dry_exact_current_source_and_no_previous_columns_changed(self):
        self.assertEqual(self.new,packed.unpack(self.job))
        self.assertTrue({(x,z) for x,y,z in self.new}.isdisjoint({(x,z) for x,y,z in {*self.old,*self.water}}))
        self.assertTrue(all(v!='water' for v in self.new.values()))
        self.assertEqual({x['realm'] for x in self.job['chunks']},{'zapdos'})
        self.assertTrue(self.job['private_test'])
        if PRIOR:self.assertGreater(self.proof['prior_staged_jobs_checked'],120)

    def test_exact_roads_and_unpopulated_field(self):
        self.assertEqual(self.proof['south_contact'],[(2209,138,-586),(2210,138,-586)])
        self.assertEqual(self.proof['north_contact'],[(2252,143,-672),(2253,143,-672)])
        self.assertEqual(self.proof['status'],'authored_late_hunt_topography_no_spawns_no_install')


if __name__=='__main__':
    MASK=sys.argv[1]
    PRIOR=sys.argv[2] if len(sys.argv)>2 else None
    unittest.main(verbosity=2,argv=[sys.argv[0]])
