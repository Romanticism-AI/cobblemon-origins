"""Exact authored 4–6 check over the integrated Shelterwood base."""
from collections import deque
import json
from math import floor,ceil,hypot
import os
from pathlib import Path
import unittest
import hangingwater_pass as h

def distance(data,start,end):
    at,_=h.voxels(data)
    seen={start:0};q=deque([start])
    while q:
        x,y,z=q.popleft()
        if (x,y,z)==end:return seen[x,y,z]
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if not(0<=u<data['width'] and 0<=v<data['depth']):continue
            for k in (y,y-1,y+1):
                p=u,k,v
                if p in seen or at(u,k-1,v) in h.AIRLIKE|{'water'}:continue
                if any(at(u,k+j,v) not in h.AIRLIKE for j in (0,1)):continue
                if k>y and at(x,k+1,z) not in h.AIRLIKE:continue
                if k<y and at(u,y+1,v) not in h.AIRLIKE:continue
                seen[p]=seen[x,y,z]+1;q.append(p)
    return None

class HangingwaterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=json.loads(Path(os.environ['HANGINGWATER_SOURCE']).read_text())
        p=os.environ.get('ICEGLASS_DUNGEON')
        cls.d=h.generate(cls.base,h.load_dungeon(Path(p) if p else None))
        at,_=h.voxels(cls.d);cls.at=staticmethod(at)
        cls.r=h.walk(cls.d)
    def test_base_and_only_articuno_spawn_stay_unchanged(self):
        self.assertEqual(self.d['terrain'][:432],self.base['terrain'])
        self.assertEqual(self.d['blocks'][:len(self.base['blocks'])],self.base['blocks'])
        self.assertEqual(self.d['realms'],self.base['realms'])
        self.assertEqual(self.d['width']*self.d['depth'],194560)
        self.assertIn((174,85,431),self.r)
        self.assertIn((174,85,432),self.r)
    def test_physical_routes_and_milestone_spacing(self):
        for k in h.PASSES:
            invalid=[(x,y+1,z) for x,z,y in self.d['routes'][k] if (x,y+1,z) not in self.r]
            self.assertFalse(invalid,k)
        for name,v in h.SITES.items():
            self.assertIn((v['x'],v['feet_y'],v['z']),self.r,name)
        self.assertGreaterEqual(distance(self.d,(145,73,385),h.ENTRY),190)
        if self.d['upper_pass_stage']=='authored_volume':
            self.assertIn((214,79,554),self.r)
        self.assertTrue(all(self.d['terrain'][z][x][0]>=86 for x in range(194,236) for z in range(554,605)))
    def test_real_ore_outcrop_use_and_forge(self):
        info=self.d['articuno_upper_pass']
        self.assertEqual(self.at(*info['forge']['bench']),'blast_furnace')
        self.assertEqual(info['forge']['feet'],[188,76,490])
        for ore in info['resources']:
            x,y,z=ore['block']
            self.assertEqual(self.at(x,y,z),'iron_ore')
            self.assertIn(tuple(ore['use_from']),self.r)
            self.assertIn(self.at(x,y+1,z),h.AIRLIKE)
        self.assertEqual(len(info['resources']),3)
    def test_actual_eye_reveal_and_hydrology(self):
        for c in self.d['upper_pass_cameras']:self.assertIn(tuple(c['feet']),self.r)
        goal=(214.5,81,552.5)
        for x,y,z in ((211,79,530),(216,80,540),(217,79,546)):
            eye=(x+.5,y+1.62,z+.5)
            step=tuple(b-a for a,b in zip(eye,goal));n=ceil(hypot(*step)*12)
            for i in range(1,n):
                p=tuple(floor(a+b*i/n) for a,b in zip(eye,step))
                self.assertIn(self.at(*p),h.AIRLIKE,p)
        main=[]
        for z in range(432,608):
            x=round(h.line(h.RIVER,z)[0]);main.append(self.d['terrain'][z][x][2])
        self.assertTrue(all(v is not None for v in main))
        self.assertTrue(all(a>=b for a,b in zip(main,main[1:])))
        self.assertTrue(all(p[2]>=q[2] for p,q in zip(h.TRIBUTARY,h.TRIBUTARY[1:])))

if __name__=='__main__':unittest.main()
