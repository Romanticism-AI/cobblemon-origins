"""Exact terrain breadth, old-site isolation and two access checks."""
import gzip
from pathlib import Path
import sys
import unittest

import moraine_approach as packed
import rushwater_washlands as a


class WashlandsAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress(Path(MASK).read_bytes())
        cls.job,cls.preview,cls.proof=a.verify(cls.raw)
        cls.prior,cls.old_wet,cls.new,cls.water,cls.routes=a.terrain()

    def test_real_width_not_rectangle_and_both_routes_usable(self):
        p=self.proof
        self.assertGreaterEqual(p['connected_east_west_span'],130)
        self.assertGreaterEqual(p['actual_east_west_steps'],130)
        self.assertGreater(p['exact_new_reachable_columns'],12_000)
        self.assertNotEqual(p['old_road_join'],p['old_flats_join'])
        z0,z1=a.SCOPE[1],a.SCOPE[3];x0,x1=a.SCOPE[0],a.SCOPE[2]
        cols=len({(x,z) for x,y,z in self.new})
        self.assertLess(cols/((z1-z0+1)*(x1-x0+1)),.65)
        self.assertTrue(p['verified_wet_and_dry_contacts'])

    def test_previous_terrain_unchanged_and_exact_dry_job(self):
        self.assertEqual(packed.unpack(self.job),self.new)
        self.assertTrue({(x,z) for x,y,z in {*self.new,*self.water}}.isdisjoint({(x,z) for x,y,z in {*self.prior,*self.old_wet}}))
        self.assertTrue(all(m!='water' for m in self.new.values()))
        self.assertTrue(all(c['realm']=='zapdos' for c in self.job['chunks']))
        self.assertTrue(self.job['private_test'])

    def test_two_distinct_liveable_boundaries_and_pool_containment_only_offline(self):
        combined={**self.prior,**self.new}
        ctr=a.geom.vox_dist(combined,a.TARGET)
        self.assertIn(a.ROAD_OLD,ctr)
        self.assertIn(a.FLATS_OLD,ctr)
        cut={p:v for p,v in combined.items() if not (869<=p[0]<=879 and 603<=p[2]<=611)}
        dist=a.geom.vox_dist(cut,a.TARGET)
        self.assertNotIn(a.ROAD_JOIN,dist)
        self.assertIn(a.FLATS_OLD,dist)
        for x,y,z in self.water:
            for p in ((x,y-1,z),(x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1)):
                self.assertTrue(p in self.water or p in self.new)
        self.assertEqual(len(self.preview['source_cells']),2865)
        materials=set(self.new.values())
        self.assertTrue({'basalt','andesite','clay','tuff','polished_tuff'}<=materials)


if __name__=='__main__':
    MASK=sys.argv[1]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
