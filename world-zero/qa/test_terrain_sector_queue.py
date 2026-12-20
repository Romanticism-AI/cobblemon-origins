from collections import Counter
import unittest
from terrain_sector_queue import candidate_rows,sector

class Sectors(unittest.TestCase):
    def test_negative_coords_and_gap_priority_not_square_world_claim(self):
        self.assertEqual(sector(-1,-129),(-1,-2))
        reserve=Counter({('articuno',0,0):16000,('articuno',1,0):15000,('articuno',2,0):15000,('zapdos',0,0):2000})
        built=Counter({('articuno',0,0):1000,('articuno',1,0):2000,('articuno',2,0):14000})
        edges=Counter({('articuno',0,0):9,('articuno',1,0):19,('articuno',2,0):1000,('zapdos',0,0):100})
        result=candidate_rows(reserve,built,edges)
        self.assertEqual([r['sector'] for r in result[0]['prioritySectors']],[[1,0],[0,0]])
        self.assertEqual(result[1]['prioritySectors'],[])
        self.assertEqual(result[0]['prioritySectors'][0]['boundsXZ'],[128,0,255,127])
if __name__=='__main__':unittest.main()
