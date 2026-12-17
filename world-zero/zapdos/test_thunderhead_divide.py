"""Geometry and physical separation tests for the exact compiled Thunderhead."""
import argparse
import json
from math import floor
from pathlib import Path
import unittest

import thunderhead_divide as t


class ThunderheadAcceptance(unittest.TestCase):
    def test_previous_world_exactly_preserved(self):
        d,b=self.world,self.base
        self.assertEqual((d['width'],d['depth']),(320,768))
        self.assertEqual(d['terrain'][:t.SEAM],b['terrain'])
        self.assertEqual(d['blocks'][:len(b['blocks'])],b['blocks'])
        self.assertEqual(d['realms'],b['realms'])
        self.assertEqual(d['zapdos_thunderhead']['status'],'geometry_only_dormant_unplaced')

    def test_continuous_routes_and_safety_tradeoff(self):
        self.assertIn(t.JOIN,self.dist)
        for k in t.ROUTES:
            for x,z,y in self.world['routes'][k]:
                self.assertIn((x,y+1,z),self.dist)
        for v in t.SITES.values():
            self.assertIn((v['x'],v['feet_y'],v['z']),self.dist)
        lee=self.world['routes']['Lee Road']
        lee=lee[lee.index([136,630,85]):lee.index([167,686,92])+1]
        high=self.world['routes']['Crown Traverse']
        self.assertLess(len(high),len(lee)-10)
        def largest_drop(path):
            best=0
            for x,z,y in path:
                for u,v in ((x-2,z),(x+2,z),(x,z-2),(x,z+2)):
                    h=next(h for h in range(y+4,50,-1) if self.at(u,h,v) not in t.fen.AIRLIKE)
                    best=max(best,y-h)
            return best
        self.assertLess(largest_drop(lee),4)
        self.assertGreaterEqual(largest_drop(high),6)
        self.assertGreater(self.dist[t.ENTRY]-self.dist[g_fulgar],180)

    def test_underflow_and_habitat(self):
        m=self.world['zapdos_thunderhead']
        self.assertEqual(self.at(*m['bridge_underflow']),'water')
        self.assertIn((188,95,690),self.dist)
        self.assertNotEqual(self.at(188,94,690),'water')
        for h in m['habitats']:
            self.assertGreater(len(h['cells']),15)
            self.assertTrue(all(tuple(pos) in self.dist for pos in h['cells']))

    def test_exact_entrance_then_controls_and_outdoor_bowl(self):
        m=self.world['zapdos_thunderhead']
        self.assertIn(t.NEXT,self.dist)
        for v in m['cameras']:self.assertIn(tuple(v['feet']),self.dist)
        origin=(196.5,101.62,722.5);target=(203.5,101.7,725.5)
        for i in range(1,100):
            cell=tuple(floor(a+(b-a)*i/100) for a,b in zip(origin,target))
            self.assertIn(self.at(*cell),t.fen.AIRLIKE)
        self.assertEqual(m['dungeon']['status'],'authored_volume')
        self.assertEqual(len(m['controls']),5)
        self.assertTrue(all(tuple(pos) in self.dist for pos in m['controls'].values()))
        for x,z in ((243,725),(238,733),(231,721)):
            for y in range(107,139):self.assertEqual(self.at(x,y,z),'air')


g_fulgar=(108,84,550)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--galescar',type=Path,required=True)
    p.add_argument('--world',type=Path,required=True)
    a=p.parse_args()
    ThunderheadAcceptance.base=json.loads(a.galescar.read_text())
    ThunderheadAcceptance.world=json.loads(a.world.read_text())
    ThunderheadAcceptance.dist=t.g.walk(ThunderheadAcceptance.world)
    ThunderheadAcceptance.at=staticmethod(t.fen.read(ThunderheadAcceptance.world))
    unittest.main(argv=['thunderhead_acceptance'],verbosity=2)
