import os
from pathlib import Path
import unittest

from audit_frostpine_meltwater import audit, depressions


class FrostpineWetScope(unittest.TestCase):
    def test_containment_requires_all_neighbors_not_just_a_low_cell(self):
        apron={(x,z):3 for x in range(5) for z in range(5)}
        apron[2,2]=0
        apron[1,2]=1
        self.assertIn((1,{(2,2),(1,2)}),depressions(apron))
        apron[0,2]=1
        self.assertNotIn((1,{(2,2),(1,2)}),depressions(apron))
        self.assertFalse(any(height==1 for height,_ in depressions(apron)))

    @unittest.skipUnless(os.getenv('ORIGINS_EVIDENCE_ROOT') and os.getenv('ORIGINS_FROSTPINE_MELTWATER_REHEARSAL'),
                         'requires exact reviewed authored and Anvil fixtures')
    def test_exact_export_remains_dry_and_proposed_bowl_is_minimal(self):
        r=audit(Path(os.environ['ORIGINS_EVIDENCE_ROOT'])/'hunts',
                Path(os.environ['ORIGINS_FROSTPINE_MELTWATER_REHEARSAL']))
        self.assertEqual(r['existing_contained_basins'],0)
        self.assertEqual(r['existing_fluid_blocks'],0)
        self.assertEqual(r['existing_reed_hosts'],0)
        p=r['proposal']
        self.assertEqual(len(p['tuff_cells_to_replace_in_a_separate_approved_hydrology_pass']),5)
        self.assertEqual(len(p['same_height_tuff_rim_keep']),9)
        self.assertEqual(len(p['stone_floor_keep']),5)
        self.assertEqual(p['mouth_to_banks_dry_steps'],[39,42])
        self.assertEqual((p['dry_rear_steps_unchanged'],p['dry_reverse_rear_steps']),(48,48))
        self.assertFalse(r['native_fishing_compiled'] or r['cook_path_armed'] or r['world_modified'])


if __name__=='__main__':
    unittest.main()
