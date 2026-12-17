import json
import os
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/"moltres"))

from canonical_frostpine import bind as frost_sites, build as frost
from canonical_stormfern import bind as fern_sites, build as fern
from moltres.canonical_blackglass import bind as ore_sites, build as ore
from harvest_feedback import countdown


class HarvestFeedback(unittest.TestCase):
    def test_countdown_only_touches_player_scratch_and_rounds_up(self):
        code = countdown('example_', '#node', 'example_due', '#global', 'example_now', 'Rest: ')
        self.assertIn('@s example_wait = #node example_due', code[0])
        self.assertIn('@s example_wait -= #global example_now', code[1])
        self.assertIn('matches ..0 run return 0', code[2])
        self.assertIn('@s example_wait 19', code[3])
        self.assertIn('@s example_wait /= #twenty example_wait', code[4])
        self.assertEqual(json.loads(code[5].removeprefix('title @s actionbar '))[1],
                         {'score': {'name': '@s', 'objective': 'example_wait'}})

    def test_without_bound_sites_no_hud(self):
        for build in (frost, fern, ore):
            packed = build()
            self.assertNotIn('actionbar', ''.join(packed.values()))

    @unittest.skipUnless(os.environ.get('ORIGINS_EVIDENCE_ROOT'), 'exact review evidence not supplied')
    def test_every_reviewed_node_reports_only_after_a_genuine_attempt(self):
        p=Path(os.environ['ORIGINS_EVIDENCE_ROOT'])
        nodes, court=fern_sites(p)
        for pack in (frost(frost_sites(p)), fern(nodes,court), ore(ore_sites(p)['nodes'])):
            hits=[k for k in pack if k.startswith('hit/')]
            self.assertEqual(len(hits),3)
            for hit in hits:
                node=hit.split('/')[1]
                self.assertIn('return run function', pack[hit])
                self.assertIn('/'+node, pack[hit])
                self.assertIn('claimed/'+node, pack[hit])
                self.assertIn('recovering/'+node, pack[hit])
                self.assertNotIn('actionbar',pack['node/'+node])
                self.assertIn('actionbar',pack['recovering/'+node])
                self.assertIn('actionbar',pack['claimed/'+node])
                self.assertIn('when the sparks appear',pack[hit])


if __name__ == '__main__':
    unittest.main()
