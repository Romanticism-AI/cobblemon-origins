import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import ashford_channel as art

class MoltresCorridorTest(unittest.TestCase):
    def test_control_interpolation_never_diagonal(self):
        walk=art.interpolate([(0,64,0),(8,68,3),(10,66,1)])
        self.assertEqual((walk[0],walk[-1]),((0,64,0),(10,66,1)))
        for (a,y,b),(c,h,d) in zip(walk,walk[1:]):
            self.assertEqual(abs(c-a)+abs(d-b),1)
            self.assertLessEqual(abs(h-y),1)
        with self.assertRaises(ValueError):art.interpolate([(0,64,0),(1,67,0)])

    def test_independent_voxel_navigation_can_independently_reject_blocked_jump(self):
        dry={(0,63,0):'basalt',(1,64,0):'basalt',(2,64,0):'basalt'}
        start=(0,64,0);dest=(2,65,0)
        self.assertEqual(art.independent_walk(dry,start,dest,[dest])['shortest_four_neighbour_steps'],2)
        with self.assertRaises(ValueError):
            art.independent_walk(dry|{(0,66,0):'basalt'},start,dest,[dest])

    def test_old_source_join_uses_exposed_clear_one_block_step(self):
        old={(0,0):60,(1,0):60,(2,0):61}
        steps=art.exposed_join(old,(0,61,0),(3,62,0))
        self.assertEqual(steps,[(0,61,0),(1,61,0),(2,62,0)])
        with self.assertRaises(ValueError):art.exposed_join(old,(0,61,0),(3,64,0))

if __name__=='__main__':unittest.main()
