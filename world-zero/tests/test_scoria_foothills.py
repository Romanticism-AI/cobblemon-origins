import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import scoria_foothills as f


class ScoriaTest(unittest.TestCase):
    def test_real_off_route_area_and_contour_plausibility(self):
        self.assertTrue(f.inside(-1010,690))
        self.assertFalse(f.inside(-934,690))
        self.assertFalse(f.inside(-1108,615))
        self.assertGreater(f.natural(-1087,660),f.natural(-975,680)+5)

    def test_exterior_lip_blocks_ordinary_steps_without_forcing_all_edges_open(self):
        heights={(0,0):90,(0,1):91,(1,1):92,(1,2):96,(2,1):93,(3,1):101}
        seen=f.flood(heights,(0,90,0))
        self.assertEqual(seen,{(0,0),(0,1),(1,1),(2,1)})
        self.assertNotIn((1,2),seen)

    def test_pinned_existing_column_remains_immutable(self):
        p=f.EMBER_GATE
        old={(p[0],p[2]):p[1]-1}
        with self.assertRaisesRegex(ValueError,'alter a prior surface'):
            f.build(old)
        self.assertEqual(old,{(p[0],p[2]):p[1]-1})

    def test_two_gates_share_field_but_no_artificial_coordinates(self):
        self.assertNotEqual(f.EMBER_GATE,f.ASH_GATE)
        self.assertEqual(f.TRACKS[0][-1],f.CORE)
        self.assertEqual(f.TRACKS[1][-1],f.CORE)
        for path in f.TRACKS:
            a=f.ash.interpolate(path)
            for (x,y,z),(u,h,v) in zip(a,a[1:]):
                self.assertEqual(abs(x-u)+abs(z-v),1)
                self.assertLessEqual(abs(y-h),1)

if __name__=='__main__':unittest.main()
