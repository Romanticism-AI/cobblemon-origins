import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import ashen_crown_interior as c


class AshenCrownTest(unittest.TestCase):
    def test_actual_roofed_chambers_and_dais_away_from_guardian(self):
        blocks,_,rooms,_,vents=c.compiled({})
        self.assertEqual(len(vents),6)
        for name,(x,y,z),_,_,height in c.ROOMS:
            self.assertGreater(len(rooms[name]),325)
            self.assertIn((x,y-1,z),blocks)
            self.assertIn((x,y+height,z),blocks)
            self.assertTrue(all((x,y+d,z) not in blocks for d in range(3)))
        x,y,z=c.PLINTH
        self.assertEqual(blocks[x,y+1,z],'calcite')
        self.assertNotEqual(c.PLINTH,c.ANCHORS['guardian'])
        self.assertTrue(c.terrain.open_pad(blocks,c.ANCHORS['guardian']))

    def test_emergency_rim_links_are_real_outward_rooms(self):
        spine={(x,z):y for x,y,z in c.ash.interpolate(c.RIM)}
        for room,link in zip(c.ROOMS,c.ROOM_RETURNS):
            self.assertEqual(link[0],room[1])
            x,y,z=link[-1]
            self.assertEqual(spine[x,z],y)
        self.assertEqual(len(set(c.ANCHORS.values())),6)

    def test_no_placing_over_old_quarry_or_real_rim(self):
        p=c.RETURN;past={(p[0],p[2]):p[1]-1}
        with self.assertRaisesRegex(ValueError,'original summit rim'):
            c.compiled(past)

if __name__=='__main__':unittest.main()
