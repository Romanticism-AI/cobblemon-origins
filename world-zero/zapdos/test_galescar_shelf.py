"""Run against compiled Reedlock Fen and the extracted Galescar geometry."""
import argparse
from math import floor
from pathlib import Path
import json
import unittest

import galescar_shelf as g


class ShelfAcceptance(unittest.TestCase):
    def test_base_and_dormancy(self):
        d,b=self.world,self.base
        self.assertEqual(d['terrain'][:g.SEAM],b['terrain'])
        self.assertEqual(d['blocks'][:len(b['blocks'])],b['blocks'])
        self.assertEqual(d['realms'],b['realms'])
        self.assertEqual(d['zapdos_galescar']['status'],'geometry_only_dormant_unplaced')

    def test_route_braid_and_spacing(self):
        self.assertIn(g.SEAM_FEET,self.dist)
        for name in g.ROUTES:
            for x,z,y in self.world['routes'][name]:self.assertIn((x,y+1,z),self.dist)
        for v in g.SITES.values():
            self.assertIn((v['x'],v['feet_y'],v['z']),self.dist)
        self.assertGreater(self.dist[g.ENTRANCE]-self.dist[g.fen.INLET],100)
        high={(x,y+1,z) for x,z,y in self.world['routes']['Galecrest Spur']}
        road={(x,y+1,z) for x,z,y in self.world['routes']['Cinderfreight Road']}
        self.assertGreater(len(high-road),65)
        self.assertGreater(max(y for x,y,z in high)-min(y for x,y,z in high),9)

    def test_real_geology_and_services(self):
        for pos,feet in g.ORE_SPOTS:
            self.assertEqual(self.at(*pos),'iron_ore')
            self.assertIn(feet,self.dist)
        self.assertIn(g.FORGE_FEET,self.dist)
        self.assertEqual(self.at(157,79,501),'blast_furnace')
        row=self.world['terrain'][518]
        self.assertTrue(any(m in ('basalt','tuff') for h,m,w in row[95:165]))
        self.assertTrue(any(m=='mud' for h,m,w in row[182:225]))
        self.assertTrue(any(w is not None for h,m,w in row[199:230]))

    def test_inlet_sight_and_roof_reserve(self):
        self.assertIn((107,84,550),self.dist)
        origin=(121.5,85.62,544.5);target=(108.5,85.5,550.5)
        for i in range(1,100):
            cell=tuple(floor(a+(b-a)*i/100) for a,b in zip(origin,target))
            self.assertIn(self.at(*cell),g.AIRLIKE)
        self.assertTrue(all(self.world['terrain'][z][x][0]>=92
                            for x in range(92,108) for z in range(542,559)))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--reedlock',type=Path,required=True)
    p.add_argument('--world',type=Path,required=True)
    a=p.parse_args()
    ShelfAcceptance.base=json.loads(a.reedlock.read_text())
    ShelfAcceptance.world=json.loads(a.world.read_text())
    ShelfAcceptance.dist=g.walk(ShelfAcceptance.world)
    ShelfAcceptance.at=staticmethod(g.fen.read(ShelfAcceptance.world))
    unittest.main(argv=['galescar_test'],verbosity=2)
