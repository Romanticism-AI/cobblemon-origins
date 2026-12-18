import os
from pathlib import Path
import unittest

from slagveil_private_habitat import BED, NS, STAND, build, verify
from ten_field_coverage import distances, trail_summary


class DryGraph(unittest.TestCase):
    def test_cardinal_bidirectional_and_limited_vertical_travel(self):
        stands=lambda *ys: sum(1<<(64+y) for y in ys)
        graph={(0,0): stands(60), (0,1): stands(61,79), (1,1): stands(62),
               (2,2): stands(62), (3,3): stands(62)}
        points={(0,0,0),(0,79,1),(1,62,1),(2,62,2),(3,62,3)}
        self.assertEqual(distances(graph,(0,60,0),points),{(1,62,1):2})
        self.assertEqual(distances(graph,(1,62,1),{(0,60,0)}),{(0,60,0):2})
        with self.assertRaises(ValueError):
            distances(graph,(1,61,1),points)

    def test_trail_rejects_diagonal_or_unsupported_steps(self):
        graph={(0,0):1<<64, (1,1):1<<64}
        routes=[dict(name='broken',realm='articuno',feet=(0,0,0),
                     paths=[[(0,0,0),(1,0,1)],[(1,0,1),(0,0,0)]])]
        with self.assertRaisesRegex(ValueError,'Non-reciprocal'):
            trail_summary(graph,routes)
        routes[0]['paths'][0][1]=(1,0,0)
        with self.assertRaisesRegex(ValueError,'differs'):
            trail_summary(graph,routes)

    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_actual_slagveil_footprint_and_only_one_native_command(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        fi=w/'origins-stage33-fixtures'
        args=(fi/'ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
              fi/'eight-fields/ORIGINS-Eight-Fields-Terrain.zip',
              w/'origins-moltres-leeworks/Final/Slagveil-Ravine-Private.zip',
              w/'origins-canonical-approved-trial/catalog.json')
        p=verify(*args)
        self.assertEqual(p['pins'][0][:3],STAND)
        self.assertEqual(p['retreat'][0],BED)
        self.assertEqual(len(p['pins']),10)
        self.assertEqual(p['min_bed_buffer'],7)
        files=build(p)
        self.assertIn('owzp_lv matches 7..10',files[f'data/{NS}/function/eligible.mcfunction'])
        self.assertEqual([v for v in files.values() if '$spawnpokemon' in v],
                         ['$spawnpokemon $(species) level=8 uncatchable\n'])
        self.assertNotIn('$spawnpokemon',''.join(build(p,stock=True).values()))
        self.assertNotIn('loot give',''.join(files.values()))
        self.assertNotIn('experience add',''.join(files.values()))
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            verify(args[1],*args[1:])


if __name__=='__main__':
    unittest.main()
