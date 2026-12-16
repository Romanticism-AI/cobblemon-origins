from math import ceil, floor, hypot
import unittest
import world

class QuebradaCiega(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=world.build()
        cls.closed=world.reachable(cls.data)
        cls.open=world.reachable(cls.data,True)
        cls.layers={(x,y,z):m for x,y,z,m in cls.data['blocks']}

    def ray(self,a,b):
        delta=tuple(q-p for p,q in zip(a,b))
        steps=ceil(hypot(*delta)*8)
        for i in range(1,steps):
            x,y,z=(floor(p+q*i/steps) for p,q in zip(a,delta))
            if world.voxel(self.data,self.layers,x,y,z) not in world.SOLID_EXCEPT:
                return False
        return True

    def test_watershed_not_color_swap(self):
        d=self.data
        for z in range(d['depth']):
            x=round(world.river(z))
            self.assertEqual(d['terrain'][z][x][2],world.stream_height(z))
            if z:
                self.assertLessEqual(world.stream_height(z),world.stream_height(z-1))
        self.assertGreater(d['terrain'][37][29][0]-d['terrain'][63][48][0],9)
        self.assertGreater(sum(c[1]=='mud' for line in d['terrain'] for c in line),100)
        self.assertGreater(sum(c[1]=='podzol' for line in d['terrain'] for c in line),400)
        self.assertTrue(any(m=='reeds' for x,y,z,m in d['blocks']))

    def test_route_all_centrelines_navigable(self):
        for name,route in self.data['routes'].items():
            self.assertTrue(route)
            self.assertFalse([(x,z,y) for x,z,y in route if (x,z,y) not in self.closed],name)
        self.assertGreater(len(self.data['routes']['ridge']),len(self.data['routes']['river'])+25)
        self.assertIn((39,94,54),self.closed)
        self.assertIn((84,41,57),self.closed)
        self.assertIn((101,42,57),self.closed)

    def test_open_return_saves_twenty_voxel_moves(self):
        self.assertNotIn((61,75,55),self.closed)
        self.assertIn((61,75,55),self.open)
        self.assertGreaterEqual(self.closed[(101,42,57)]-self.open[(101,42,57)],18)
        self.assertIn((65,30,57),self.closed)
        gone=dict(self.data,blocks=[b for b in self.data['blocks'] if not(51<=b[0]<=79 and 28<=b[2]<=32)])
        self.assertNotIn((101,42,57),world.reachable(gone))
        self.assertIn((101,42,57),world.reachable(gone,True))

    def test_approach_visibility_does_not_depend_on_atlas(self):
        self.assertTrue(self.ray((39.5,56.62,112.5),(39.5,56.5,101.2)),'refuge')
        self.assertTrue(self.ray((84.5,59.62,41.5),(89.5,59.5,42.5)),'sluice')
        self.assertIn(world.voxel(self.data,self.layers,28,71,32),{'air','grass','short_grass','fern'})
        self.assertTrue(any(world.voxel(self.data,self.layers,x,74,z) in ('granite','terracotta','dripstone_block')
                            for x in range(24,31) for z in range(30,36)))

    def test_deterministic(self):
        self.assertEqual(self.data,world.build())

    def test_gallery_cut_tailrace_and_work_bay(self):
        d=self.data
        v=lambda x,y,z:world.voxel(d,self.layers,x,y,z)
        # Water is functional floor-level geometry, not a full wall recolor.
        # West, north and south boundaries remain closed; deep cave feeds it.
        for x in range(86,104):
            self.assertTrue(all(v(x,57,z)=='water' for z in (38,39)),x)
            self.assertTrue(all(v(x,56,z) not in world.SOLID_EXCEPT for z in (38,39)),x)
            self.assertFalse(v(x,57,37) in world.SOLID_EXCEPT,x)
            self.assertFalse(v(x,57,40) in world.SOLID_EXCEPT,x)
        for z in (38,39):
            self.assertFalse(v(85,57,z) in world.SOLID_EXCEPT)
        self.assertEqual(v(94,58,46),'crafting_table')
        self.assertTrue(self.ray((88.5,59.62,41.5),(89.0,59.3,39.5)),'side water window')
        self.assertEqual(v(85,59,39),'weathered_copper')
        self.assertEqual(v(95,58,45),'barrel')
        self.assertEqual(v(103,58,43),'copper_block')
        self.assertIn((84,41,57),self.closed)
        self.assertIn((101,42,57),self.closed)

    def test_gallery_through_route_reverse_visibility(self):
        self.assertTrue(self.ray((97.5,59.62,42.5),(86.5,59.5,41.5)))
        for x in range(87,97):
            self.assertIn((x,42,57),self.closed,x)
        self.assertIn('tuff_bricks', {self.layers[(90,y,40)] for y in (58,59,60)})
        self.assertEqual(self.layers[(91,63,42)],'polished_andesite')
        self.assertEqual(self.layers[(96,57,44)],'weathered_copper')

if __name__=='__main__':
    unittest.main()
