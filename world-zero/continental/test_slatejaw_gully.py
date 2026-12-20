"""Slatejaw native terrain shape and exact eye-ray controls."""
import unittest

from slatejaw_gully import area
from slatejaw_gully import MOUTH_THROAT, SITE, CHAMBER, SEAM, sight

class SlatejawChecks(unittest.TestCase):
    def test_cavity_cross_sections_are_connected_and_asymmetric(self):
        self.assertIn((SITE[0],SITE[2]),area())
        self.assertIn((CHAMBER[0],CHAMBER[2]),area())
        self.assertEqual(MOUTH_THROAT[SITE[0]][2],SITE[1])
        self.assertEqual(MOUTH_THROAT[CHAMBER[0]][2],CHAMBER[1])
        self.assertGreater(MOUTH_THROAT[CHAMBER[0]][1]-MOUTH_THROAT[CHAMBER[0]][0],
                           MOUTH_THROAT[SITE[0]][1]-MOUTH_THROAT[SITE[0]][0])
        for x,z in area():
            self.assertEqual((x//512,z//512),(-2,4))

    def test_solid_retreat_screen_is_not_the_same_as_empty_space(self):
        target=SEAM[0]+.5,SEAM[1]+1.62,SEAM[2]+6.5
        cut=(SEAM[0],SEAM[1]+1,SEAM[2]+3)
        self.assertIsNone(sight({},SEAM,target))
        self.assertEqual(sight({cut:'minecraft:basalt'},SEAM,target),cut)

if __name__=='__main__':unittest.main()
