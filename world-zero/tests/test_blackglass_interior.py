import sys
from pathlib import Path
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import blackglass_interior as h
import kilnward_switchbacks as k


class BlackglassTest(unittest.TestCase):
    def test_distinct_roofed_chambers_have_collidable_floors(self):
        solid,_,rooms,foot,vents=h.compiled({})
        self.assertEqual(h.MILESTONE,k.START)
        for name,(x,y,z),_,_,roof in h.ROOMS:
            self.assertIn((x,y-1,z),solid)
            self.assertIn((x,y+roof,z),solid)
            self.assertTrue(all((x,y+d,z) not in solid for d in range(3)))
            self.assertGreater(sum((a,foot[a,b]+roof,b) in solid for a,b in rooms[name]),200)
        self.assertEqual(len(vents),6)

    def test_three_lateral_legs_tap_independent_stair(self):
        stair={(x,z):y for x,y,z in h.ash.interpolate(h.STAIR)}
        self.assertEqual(len(set(h.ANCHORS.values())),6)
        for spur,room in zip(h.SPURS,h.ROOMS):
            self.assertEqual(spur[0],room[1])
            x,y,z=spur[-1]
            self.assertEqual(stair[x,z],y)

    def test_source_pin_rejects_unreviewed_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'prototype.json';p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'18 unchanged'):
                h.load_kiln(Path(d),'hash',{})
            self.assertEqual(p.read_text(),'{}')

    def test_prior_column_is_not_patched_to_fit(self):
        k=h.RETURN
        old={(k[0],k[2]):k[1]-1}
        with self.assertRaisesRegex(ValueError,'crosses the previous spine'):
            h.compiled(old)
        self.assertEqual(old,{(k[0],k[2]):k[1]-1})

if __name__=='__main__':unittest.main()
