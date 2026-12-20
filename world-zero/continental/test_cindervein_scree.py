"""Plain terrain and native ray controls for exposed Cindervein scree."""
import unittest

from cindervein_scree import bed,eye,SEAM,SITE,WATCH,RETREAT

class CinderveinTests(unittest.TestCase):
    def test_fan_sits_inside_separate_kilnward_native_region(self):
        f=bed()
        self.assertIn((SITE[0],SITE[2]),f)
        self.assertIn((WATCH[0],WATCH[2]),f)
        self.assertIn((RETREAT[0],RETREAT[2]),f)
        self.assertNotIn((SEAM[0],SEAM[2]),f)
        self.assertTrue(all((x//512,z//512)==(-3,4) for x,z in f))

    def test_exposed_mineral_face_can_screen_without_creating_cave(self):
        x,y,z=WATCH;target=(x+.5,y+1.62,z-6.5)
        self.assertIsNone(eye({},WATCH,target))
        blocker=(x,y+1,z-3)
        self.assertEqual(eye({blocker:'minecraft:basalt'},WATCH,target),blocker)

if __name__=='__main__':unittest.main()
