"""Reedglass furniture must improve landmarks without narrowing gameplay routes."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import reedglass_sluice_l3 as sluice
import sparse_world


class ReedglassLandmarks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old,cls.water,cls.changed,_,cls.motifs=sluice.build_details()
        cls.base=sluice.build_details(detail=False)[2]
        cls.atlas={**cls.old,**cls.changed}

    def test_all_fixtures_use_the_prior_footprint_and_stable_native_blocks(self):
        dest={(x,z) for x,y,z in self.changed}
        self.assertEqual(dest,{(x,z) for x,y,z in self.base})
        self.assertTrue(dest.isdisjoint((x,z) for x,y,z in self.old))
        self.assertTrue(dest.isdisjoint((x,z) for x,y,z in self.water))
        self.assertTrue(set(self.changed.values())<=sparse_world.DRY)
        self.assertEqual(set(self.motifs),{'road_inlays','copper_gates','measure_racks','settling_gate',
                                         'flood_datum','flood_datum_lead',
                                         'relief_pistons','relief_apron','return_lamps','return_seam'})
        self.assertGreaterEqual(len({p for p,v in self.changed.items() if self.base.get(p)!=v}),140)

    def test_anchors_keep_exact_support_and_no_fixture_displaces_walkable_headroom(self):
        for x,y,z in {*sluice.ACTORS.values(),*(r['stand'] for r in sluice.ROOMS.values()),sluice.JOIN}:
            self.assertEqual(self.base[x,y-1,z],self.changed[x,y-1,z])
            self.assertNotIn((x,y,z),self.changed)
            self.assertNotIn((x,y+1,z),self.changed)
        for track in (sluice.SILL,sluice.LOWER,sluice.RETURN):
            for (x,z),y in sluice.cross(track).items():
                self.assertIn((x,y-1,z),self.changed)
                self.assertNotIn((x,y,z),self.changed)
                self.assertNotIn((x,y+1,z),self.changed)

    def test_return_guide_covers_the_entire_length_with_both_ends_lit(self):
        indices=sluice.RETURN_STATIONS
        self.assertEqual((indices[0],indices[-1]),(0,len(sluice.RETURN_LINE)-1))
        self.assertLessEqual(max(a-b for a,b in zip(indices[1:],indices)),6)
        for i in indices:
            x,y,z=sluice.RETURN_LINE[i]
            self.assertEqual(self.changed[x,y+3,z],'sea_lantern')
        for _,_,p in sluice.CUES:
            self.assertEqual(self.changed[p],'sea_lantern')

    def test_each_route_remains_walkable_and_return_survives_a_sealed_gate(self):
        actual=sluice.vox_dist(self.atlas,sluice.ROAD)
        for track in (sluice.SILL,sluice.LOWER,sluice.RETURN):
            for (x,z),y in sluice.cross(track).items():
                self.assertIn((x,y,z),actual)
        sealed={**self.atlas,**{(x,y,z):'stone' for x in range(1507,1510)
                for z in range(668,677) for y in range(69,73)}}
        retreat=sluice.vox_dist(sealed,sluice.ACTORS['guardian'])
        self.assertIn(sluice.ROAD,retreat)
        self.assertTrue(set(sluice.RETURN_LINE)<=retreat.keys())


if __name__=='__main__':
    unittest.main()
