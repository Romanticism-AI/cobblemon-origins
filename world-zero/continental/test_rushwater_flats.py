"""Verify dry hunt access, retained water, no old terrain edits and safe retreat."""
import gzip
from pathlib import Path
import sys
import unittest

import rushwater_flats as a


class HuntAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mask=gzip.decompress(Path(MASK).read_bytes())
        cls.job,cls.water,cls.proof=a.reports(cls.mask)

    def test_first_hunt_has_dry_access_and_back_out_independent_of_water(self):
        p=self.proof
        self.assertEqual(p['navigable_from_stormlee_dry_steps'],p['navigable_from_stormlee_preview_wet_steps'])
        self.assertLess(p['retreat_survives_lost_entrance_steps'],80)
        self.assertEqual(p['retreat_steps'],p['retreat_survives_lost_entrance_steps'])
        self.assertGreaterEqual(len(p['candidate_ground_cells']),50)
        self.assertEqual(p['status'],'first_hunt_terrain_only_no_spawns_no_install')

    def test_wet_basin_is_view_only_and_preserves_exact_road(self):
        prior,old_water,new,wet,first,second=a.build()
        self.assertEqual(len(wet),1251)
        self.assertTrue(wet and self.water['private_test'])
        self.assertTrue({(x,z) for x,y,z in {*new,*wet}}.isdisjoint({(x,z) for x,y,z in {*prior,*old_water}}))
        for x,y,z in self.proof['candidate_ground_cells']:
            for u in (-1,0,1):
                for v in (-1,0,1):
                    self.assertTrue((x+u,z+v) not in first and (x+u,z+v) not in second)
        self.assertTrue(all(op[4]!='water' for c in self.job['chunks'] for op in c['columns']))
        self.assertEqual({c['realm'] for c in self.job['chunks']},{'zapdos'})

    def test_retreat_is_second_exact_old_road_contact(self):
        self.assertEqual(self.proof['entry_outer'],(919,69,615))
        self.assertEqual(self.proof['retreat_outer'],(959,67,613))
        self.assertNotEqual(self.proof['retreat_outer'],self.proof['entry_outer'])
        self.assertEqual(self.job['mask_sha256'],a.MASK_SHA)
        self.assertTrue(self.job['private_test'])


if __name__=='__main__':
    MASK=sys.argv[1]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
