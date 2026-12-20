import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fulgar_floodplain_reach import landscape
from offline_anvil import chunk_nbt, parse_chunk


class FloodplainReach(unittest.TestCase):
    def test_passable_plants_are_strictly_optional_and_do_not_pollute_solid_heightmaps(self):
        vox={(3,72,4):'minecraft:moss_block',(3,73,4):'minecraft:fern',
             (4,72,4):'minecraft:moss_block',(4,73,4):'minecraft:short_grass'}
        actual=chunk_nbt(0,0,vox,wetland_plants=True)
        self.assertEqual(parse_chunk(actual,0,0,extra_dry={'moss_block'},wetland_plants=True),vox)
        with self.assertRaisesRegex(ValueError,'Invalid dry palette'):
            parse_chunk(actual,0,0,extra_dry={'moss_block'})
        bad=chunk_nbt(0,0,vox)
        with self.assertRaisesRegex(ValueError,'Heightmap differs'):
            parse_chunk(bad,0,0,extra_dry={'moss_block'},wetland_plants=True)

    def test_unknown_world_input_fails_closed(self):
        with TemporaryDirectory() as d:
            bad=Path(d)/'bad.zip';bad.write_bytes(b'not an exact canonical world')
            with self.assertRaises(ValueError):
                landscape(bad,bad,bad)

    @unittest.skipUnless(os.environ.get('ORIGINS_FULGAR_FRESH_DRY') and os.environ.get('ORIGINS_EVIDENCE_ROOT'),
                         'exact dry source and canonical world required')
    def test_full_sector_and_blueprint_are_distinct_from_active_play(self):
        root=Path(os.environ['ORIGINS_EVIDENCE_ROOT'])
        _,proof,ground=landscape(root/'ORIGINS-Continental-Geometry.zip',Path(os.environ['ORIGINS_FULGAR_FRESH_DRY']),
                                  root/'continent/Continental-Masks.json.gz')
        self.assertEqual(len(proof['regions']),2)
        self.assertEqual(len(ground),46225)
        self.assertGreaterEqual(proof['trees'],35)
        self.assertGreaterEqual(proof['ferns']+proof['sedges'],250)
        self.assertEqual([p['columns'] for p in proof['retainers']],[466,88])
        self.assertFalse(proof['stock_added'] or proof['water_activated'] or proof['installation_authorized'])
        self.assertEqual(proof['old_occupied_columns_edited'],0)
        access=proof['walk_access']
        self.assertEqual((access['old_walk_edges'],access['dry_candidate_edges'],
                          access['inert_water_blueprint_walk_edges']),(348,266,266))


if __name__=='__main__':
    unittest.main()
