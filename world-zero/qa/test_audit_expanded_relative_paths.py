import unittest
from audit_expanded_relative_paths import ring_geometry,drill_geometry

class TestPath(unittest.TestCase):
    def test_rift(self):
        def ground(p):return 'minecraft:andesite' if p[1]==115 else 'minecraft:air'
        self.assertEqual(ring_geometry(ground,(0.5,116,0.5),0),'SAMPLED_CLEAR')
        self.assertEqual(ring_geometry(lambda p:None,(0.5,116,0.5),0),'UNLOADED')
        self.assertEqual(ring_geometry(lambda p:'minecraft:stone' if p==(0,117,2) else ground(p),(0.5,116,0.5),0),'PATH_BLOCKED')
        self.assertEqual(ring_geometry(lambda p:'minecraft:gravel' if p[1]==115 and p[2]==4 else ground(p),(0.5,116,0.5),0),'LANDING_BLOCKED')
    def test_trace(self):
        self.assertEqual(drill_geometry(lambda p:'minecraft:air')['status'],'SAMPLED_CLEAR')
        self.assertEqual(drill_geometry(lambda p:'minecraft:cave_air')['status'],'SAMPLED_CLEAR')
        self.assertEqual(drill_geometry(lambda p:None)['status'],'UNLOADED')
        self.assertEqual(drill_geometry(lambda p:'minecraft:stone')['status'],'BLOCKED')

if __name__=='__main__':unittest.main()
