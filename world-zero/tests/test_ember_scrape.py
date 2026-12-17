import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import ashford_ember_scrape as pocket


class EmberScrapeTest(unittest.TestCase):
    def test_navigation_checks_both_height_and_headroom(self):
        b={(0,63,0):'tuff',(1,64,0):'tuff',(2,64,0):'basalt'}
        self.assertEqual(pocket.navigate(b,(0,64,0),(2,65,0)),[(0,64,0),(1,65,0),(2,65,0)])
        with self.assertRaisesRegex(ValueError,'inaccessible'):
            pocket.navigate(b|{(0,66,0):'basalt'},(0,64,0),(2,65,0))
        with self.assertRaisesRegex(ValueError,'inaccessible'):
            pocket.navigate(b,(0,64,0),(2,65,0),{(1,0)})

    def test_3_by_3_footprint_needs_3_clear_y(self):
        cells={(x,80,z):'basalt' for x in range(-1,2) for z in range(-1,2)}
        self.assertTrue(pocket.open_pad(cells,(0,81,0)))
        with self.assertRaisesRegex(ValueError,'clearance'):
            pocket.open_pad(cells|{(1,83,-1):'blackstone'},(0,81,0))

    def test_previously_authored_column_is_not_replaced(self):
        origin=pocket.EAST
        with self.assertRaisesRegex(ValueError,'old route columns'):
            pocket.floor_plan({(origin[0],origin[2]):origin[1]-1})

    def test_candidates_are_not_the_exit_throats(self):
        for feet in pocket.CANDIDATES:
            self.assertGreater(pocket.distance2(feet,pocket.EAST),64)
            self.assertGreater(pocket.distance2(feet,pocket.WEST),64)


if __name__=='__main__':unittest.main()
