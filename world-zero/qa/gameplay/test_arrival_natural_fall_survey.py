import unittest
from arrival_natural_fall_survey import survey, scaffold_plan, AIR

def earth(x,y,z):
    return 'minecraft:stone' if y<=69 else AIR

class Scan(unittest.TestCase):
    def test_flat_ground_has_no_natural_cliff_but_additive_scaffold_is_bound(self):
        home=(0,70,0)
        v=survey(earth,home)
        self.assertEqual(v['candidates'],[])
        w=v['scaffold'][0]
        plan=scaffold_plan(earth,home,w)
        self.assertEqual(len(plan['additions']),57)
        self.assertEqual(plan['minDrop'],26)
        self.assertGreaterEqual(plan['minLandingHorizontalOffsetSquared'],100)

    def test_distance_and_obstruction_fail_closed(self):
        home=(0,70,0)
        w={'base':(10,70,0),'heading':(1,0)}
        def blocked(x,y,z):
            return 'minecraft:oak_leaves' if (x,y,z)==(11,80,0) else earth(x,y,z)
        with self.assertRaises(ValueError):scaffold_plan(blocked,home,w)
        with self.assertRaises(ValueError):scaffold_plan(earth,home,{**w,'base':(8,70,0)})

    def test_physically_reachable_clean_ledge_is_preferred(self):
        def split(x,y,z):
            return 'minecraft:stone' if y<=(99 if x<=10 else 69) else AIR
        v=survey(split,(0,100,0))
        self.assertTrue(any(c['depth']==30 for c in v['candidates']))

if __name__=='__main__': unittest.main()
