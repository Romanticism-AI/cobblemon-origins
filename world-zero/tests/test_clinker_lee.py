import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import clinker_lee as c
import sparse_world as sparse


class ClinkerTest(unittest.TestCase):
    def test_contour_has_off_track_area_and_lower_dry_bowl(self):
        self.assertTrue(c.scoria.inside(-1174,2470,c.POLY))
        self.assertFalse(c.scoria.inside(-1320,2470,c.POLY))
        self.assertGreater(c.raw_height(-1249,2431),c.raw_height(-1170,2475)+12)
        self.assertGreater(c.raw_height(-1081,2527),c.raw_height(-1170,2475)+9)

    def test_treat_prior_chunks_as_locked_even_at_previously_empty_columns(self):
        mask={(x//16,z//16):(0xffff,)*16 for x in range(-1290,-930) for z in range(2280,2590)}
        past={(c.LEFT[0]//16,c.LEFT[2]//16)}
        with self.assertRaisesRegex(ValueError,'locked chunk'):
            c.geometry(mask,past,set())

    def test_chunk_edge_contacts_approach_each_other_and_keep_height(self):
        old=((-1152,116,2305),(-972,127,2463))
        for (x,y,z),(a,h,b) in zip(old,(c.LEFT,c.RIGHT)):
            self.assertEqual(abs(a-x)+abs(b-z),1)
            self.assertEqual(y,h)
            self.assertNotEqual((x//16,z//16),(a//16,b//16))
        self.assertNotEqual(c.LEFT,c.RIGHT)

    def test_substrate_is_dry_and_color_outwash_not_a_liquid(self):
        for x in range(-1270,-958,17):
            for z in range(2302,2579,19):
                for h in range(90,96):
                    for edge in (False,True):
                        self.assertIn(c.strata(x,z,h,95,edge,3.7),sparse.DRY)
    def test_eye_level_ray_rejects_hidden_target(self):
        feet=(0,64,0);target=(4,66,0)
        self.assertTrue(c.ray_clear({target:'calcite'},feet,target))
        self.assertFalse(c.ray_clear({target:'calcite',(2,66,0):'basalt'},feet,target))

    def test_construction_refuses_route_clearance(self):
        feet={c.BENCHMARKS['Clinker Bowl'][0]:64}
        x,z=next(iter(feet))
        blocks={(x,63,z):'stone'}
        with self.assertRaisesRegex(ValueError,'reserved travel corridor'):
            c.landmark_works(blocks,feet,[[(x,64,z)]],set())
        self.assertEqual(blocks,{(x,63,z):'stone'})

if __name__=='__main__':unittest.main()
