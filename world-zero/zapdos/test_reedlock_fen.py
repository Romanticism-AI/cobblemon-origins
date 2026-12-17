"""Run against the exact Stormlee source geometry and Canon dungeon via CLI."""
import argparse
import json
from math import floor
from pathlib import Path
import unittest

import reedlock_fen as fen


class ReedlockChecks(unittest.TestCase):
    def test_existing_geometry_unchanged_and_never_activated(self):
        d, b = self.world, self.base
        self.assertEqual(d['terrain'][:fen.SEAM], b['terrain'])
        self.assertEqual(d['blocks'][:len(b['blocks'])], b['blocks'])
        self.assertEqual(d['realms'], b['realms'])
        self.assertEqual(d['sandbox_arrival'], b['sandbox_arrival'])
        self.assertEqual(d['zapdos_fen']['realm_status'], 'planned_only_unplaced')
        self.assertEqual((d['width'], d['depth']), (320, 424))

    def test_route_and_last_turn_sight(self):
        self.assertGreaterEqual(self.dist[fen.INLET], 300)
        for key in fen.CUTS:
            self.assertTrue(all((x,y+1,z) in self.dist for x,z,y in self.world['routes'][key]))
        for v in fen.SITES.values():
            self.assertIn((v['x'],v['feet_y'],v['z']),self.dist)
        for view in self.world['fen_cameras']:
            self.assertIn(tuple(view['feet']),self.dist)
        origin=(220.5,74.62,362.5); aperture=(215.5,75.5,365.5)
        for step in range(1,100):
            cell=tuple(floor(a+(b-a)*step/100) for a,b in zip(origin,aperture))
            self.assertIn(self.at(*cell),fen.AIRLIKE)

    def test_crossing_and_resource_support(self):
        wet=self.world['zapdos_fen']['bridged_wet_cells']
        self.assertGreater(len(wet),8)
        for x,y,z in wet:
            self.assertEqual(self.at(x,y,z),'spruce_planks')
            water=self.world['terrain'][z][x][2]
            self.assertIsNotNone(water)
            self.assertLess(water,y)
            self.assertEqual(self.at(x,water,z),'water')
        for i in range(fen.SEAM+1,fen.DEPTH):
            self.assertLessEqual(fen.course(i)[1],fen.course(i-1)[1])
        for spot in self.world['zapdos_fen']['resources']:
            self.assertEqual(self.at(*spot['block']),spot['material'])
            self.assertIn(tuple(spot['use_from']),self.dist)
        for hunt in self.world['zapdos_fen']['hunts']:
            self.assertGreaterEqual(len(hunt['cells']),6)
            self.assertTrue(all(tuple(p) in self.dist for p in hunt['cells']))

    def test_exact_dungeon_controls_and_no_backdoor(self):
        self.assertEqual(self.world['reedglass_stage'],'authored_volume')
        for pos in (*self.world['reedglass_anchors'].values(),(214,73,365),fen.OUTLET):
            self.assertIn(tuple(pos),self.dist)
        closed=dict(self.world,blocks=self.world['blocks']+
                    [(215,y,z,'stone') for y in range(73,77) for z in range(362,369)])
        isolated=fen.walk(closed)
        self.assertNotIn(fen.OUTLET,isolated)
        self.assertNotIn((214,73,365),isolated)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--stormlee',type=Path,required=True)
    p.add_argument('--world',type=Path,required=True)
    opt=p.parse_args()
    ReedlockChecks.base=json.loads(opt.stormlee.read_text())
    ReedlockChecks.world=json.loads(opt.world.read_text())
    ReedlockChecks.dist=fen.walk(ReedlockChecks.world)
    ReedlockChecks.at=staticmethod(fen.read(ReedlockChecks.world))
    unittest.main(argv=['test_reedlock_fen.py'],verbosity=2)
