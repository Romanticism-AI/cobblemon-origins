import unittest
from macro_water_species_candidates import body_cells, wet, dry, canray, air
class WaterEnvelopeTest(unittest.TestCase):
    def test_exact_source_not_flowing_or_pure_air(self):
        self.assertTrue(wet({'Name':'minecraft:water','Properties':{'level':'0'}}))
        self.assertFalse(wet({'Name':'minecraft:water','Properties':{'level':'1'}}))
        self.assertFalse(wet({'Name':'minecraft:water'}))
        self.assertFalse(dry({'Name':'minecraft:water','Properties':{'level':'0'}}))
    def test_conservative_bbox_layers(self):
        self.assertEqual(body_cells(.5,9.05,.5,.715,1.595),[(0,9,0),(0,10,0)])
        self.assertEqual(body_cells(.5,11,.5,1.2,.8),[(x,11,z) for x in (-1,0,1) for z in (-1,0,1)])
    def test_ray_blocks_but_fluid_clear(self):
        def c(p):return {'Name':'minecraft:andesite'} if p==(1,0,0) else {'Name':'minecraft:air'}
        self.assertFalse(canray(c,(.5,.5,.5),(2.5,.5,.5)))
        self.assertTrue(canray(lambda p:{'Name':'minecraft:water','Properties':{'level':'0'}},(.5,.5,.5),(2.5,.5,.5)))
if __name__=='__main__':unittest.main()
