from os import environ
from pathlib import Path
import unittest

from ashford_wash_entrances import CHEEKS, read, sculpt
from ashford_lower_wash import NORTH
from ashford_channel import OUTWASH, interpolate


@unittest.skipUnless(environ.get('ORIGINS_TERRAIN'),'exact canonical world not supplied')
class WashEntrances(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old,_=read(Path(environ['ORIGINS_TERRAIN']))
        cls.revised,cls.proof=sculpt(cls.old)

    def test_old_road_identical_and_both_revised_turns_visible(self):
        old_road={p[::2] for p in interpolate(OUTWASH)}
        self.assertEqual({p:m for p,m in self.old.items() if p[::2] in old_road},
                         {p:m for p,m in self.revised.items() if p[::2] in old_road})
        self.assertEqual(self.proof['oldRoadComparisons'],396)
        self.assertEqual(self.proof['exactRetreatSteps'],[29,26])
        self.assertEqual(self.proof['oldDirectNumelToCinderline'],1857)
        self.assertGreaterEqual(self.proof['cue']['north']['visibleChangedTreads'],3)
        self.assertGreaterEqual(self.proof['cue']['south']['visibleChangedTreads'],3)
        self.assertFalse(self.proof['terrainInstalled'])

    def test_same_faces_shape_and_every_actual_new_cube_is_rooted(self):
        removed=self.old.keys()-self.revised.keys()
        added=self.revised.keys()-self.old.keys()
        self.assertEqual((len(removed),len(added)),(2,67))
        self.assertEqual({p[::2] for p in added},CHEEKS.keys())
        for x,y,z in added:
            self.assertIn((x,y-1,z),self.revised)

    def test_missing_signed_contact_fails(self):
        x,y,z=NORTH
        shifted=self.old.copy()
        shifted.pop((x,y-1,z))
        with self.assertRaises(ValueError):
            sculpt(shifted)


if __name__=='__main__':
    unittest.main()
