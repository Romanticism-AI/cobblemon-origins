"""Exact canonical Reedglass offline room/return and job replay regressions."""
import gzip
from pathlib import Path
import sys
import unittest

import reedglass_sluice_l3 as a
import moraine_approach as packed


class ReedglassPhysicalAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress(Path(MASK).read_bytes())
        cls.job,cls.p=a.verify(cls.raw)

    def test_distinct_rooms_gate_and_return(self):
        self.assertEqual(self.p['level'],3)
        self.assertEqual(len(self.p['rooms']),3)
        self.assertEqual(self.p['verified_eye_rays'],['entrance','gate'])
        self.assertEqual(self.p['anchors']['guardian'],(1499,69,673))
        self.assertGreater(self.p['physical_return_road_steps_when_gate_blocked'],75)
        self.assertLess(self.p['physical_return_road_steps_when_gate_blocked'],115)
        self.assertTrue(self.p['reached_identically_with_prior_water_preview'])
        self.assertGreater(len(self.p['dry_return_path']),55)

    def test_preserves_exact_all_earlier_road_columns(self):
        old,w,cells,_=a.build()
        self.assertTrue({(x,z) for x,y,z in {*old,*w}}.isdisjoint({(x,z) for x,y,z in cells}))
        self.assertEqual(cells,packed.unpack(self.job))
        self.assertEqual(len(cells),19837)
        self.assertEqual(len(self.p['return_lamps']),15)
        self.assertEqual(len(self.p['visible_markers']),5)
        self.assertEqual({v['realm'] for v in self.job['chunks']},{'zapdos'})
        self.assertTrue(self.job['private_test'])
        self.assertEqual(self.p['status'],'authored_dry_interior_no_runtime_no_install')

    def test_real_settling_channel_floors_and_adjacent_old_stitch(self):
        _,_,terrain,rooms=a.build()
        self.assertEqual((a.CONTACT,a.JOIN),((1553,69,672),(1552,69,672)))
        self.assertNotEqual(a.ROOMS['diversion']['stand'][1],a.ROOMS['relief']['stand'][1])
        self.assertTrue(any(m=='clay' for m in terrain.values()))
        self.assertTrue(any(m=='copper_block' for m in terrain.values()))
        self.assertTrue(all(terrain.get((x,y-1,z)) for x,y,z in a.ACTORS.values()))
        self.assertTrue(all(terrain.get((x,y,z)) is None and terrain.get((x,y+1,z)) is None
                            for x,y,z in a.ACTORS.values()))


if __name__=='__main__':
    MASK=sys.argv[1]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
