import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import cinderline_interior as c


class CinderlineTest(unittest.TestCase):
    def test_room_verification_uses_actual_solid_cavity_and_candidate_clearance(self):
        cells,_,rooms,feet,shafts=c.compiled({})
        for _,ch in enumerate(c.CHAMBERS):
            name,(x,y,z),_,_,roof,_=ch
            self.assertGreater(len(rooms[name]),200)
            self.assertIn((x,y-1,z),cells)
            self.assertIn((x,y+roof,z),cells)
            self.assertFalse(any((x,y+i,z) in cells for i in range(3)))
            self.assertGreater(sum((a,feet[a,b]+roof,b) in cells for a,b in rooms[name]) / len(rooms[name]),.90)
        self.assertEqual(len(shafts),6)

    def test_collision_is_rejected_without_prior_alteration(self):
        p=(c.ENTRY[0],c.ENTRY[2]);old={p:c.ENTRY[1]-1}
        with self.assertRaisesRegex(ValueError,'Approach must not modify prior'):
            c.compiled(old)
        self.assertEqual(old,{p:c.ENTRY[1]-1})

    def test_three_rooms_tap_same_return_with_distinct_actor(self):
        self.assertEqual(len(set(c.ANCHORS.values())),6)
        self.assertNotEqual(c.ANCHORS['guardian'],c.ANCHORS['combine'])
        heights={(x,z):y for x,y,z in c.ash.interpolate(c.RETREAT)}
        for connector,room in zip(c.CONNECTORS,c.CHAMBERS):
            self.assertEqual(connector[0],room[1])
            x,y,z=connector[-1]
            self.assertEqual(heights[x,z],y)

if __name__=='__main__':unittest.main()
