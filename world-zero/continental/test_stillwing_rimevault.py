"""Rimevault controls for grounding and exact east-alley ascent clearance."""
import unittest

from stillwing_rimevault import PAD,graph,sculpture

class StillwingRimevault(unittest.TestCase):
    def test_rejects_unrooted_ice_and_timber(self):
        with self.assertRaisesRegex(ValueError,'float'):
            sculpture({})

    def test_real_east_aisle_requires_full_ascent_headroom_below_roof(self):
        x,y,z=PAD
        old={(x,y-1,z):'floor',(x+1,y,z):'raised floor',(x+2,y,z):'raised floor'}
        beam={(x,y+3,z):'beam',(x+1,y+3,z):'beam',(x+2,y+3,z):'beam'}
        self.assertEqual(graph(old),graph(old|beam))
        self.assertIn((x+2,y+1,z),graph(old|beam))
        blocked=beam|{(x,y+2,z):'bad low trim'}
        self.assertNotIn((x+1,y+1,z),graph(old|blocked))

if __name__=='__main__':unittest.main()
