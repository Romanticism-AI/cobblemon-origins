import json
import os
from math import ceil,floor,hypot
from pathlib import Path
import unittest
import frostwake_ascent as f

class FrostwakeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=json.loads(Path(os.environ['HANGINGWATER_GEOMETRY']).read_text())
        d=os.environ.get('WHITEOUT_DUNGEON')
        cls.d=f.generate(cls.base,f.load_dungeon(Path(d) if d else None))
        at,_=f.voxels(cls.d);cls.at=staticmethod(at)
        cls.walk=f.walk(cls.d)
    def test_unchanged_previous_terrain_and_spawn(self):
        self.assertEqual(self.d['width']*self.d['depth'],256000)
        self.assertEqual(self.d['terrain'][:608],self.base['terrain'])
        self.assertEqual(self.d['blocks'][:len(self.base['blocks'])],self.base['blocks'])
        self.assertEqual(self.d['realms'],self.base['realms'])
        self.assertTrue(all(z>=608 for x,y,z,m in self.d['blocks'][len(self.base['blocks']):]))
        self.assertIn(f.SEAM_START,self.walk)
        self.assertIn((180,106,607),self.walk)
    def test_real_both_branches_and_level_spacing(self):
        for key in f.TRAILS:
            self.assertFalse([(x,y+1,z) for x,z,y in self.d['routes'][key] if (x,y+1,z) not in self.walk],key)
        for k,v in f.SITES.items():
            self.assertIn((v['x'],v['feet_y'],v['z']),self.walk,k)
        self.assertGreater(len(self.d['routes']['leeward_switchback']),len(self.d['routes']['northwind_traverse'])+15)
        self.assertGreaterEqual(self.walk[f.ENTRY]-self.walk[(214,79,553)],190)
        for c in self.d['capstone_cameras']:self.assertIn(tuple(c['feet']),self.walk,c['label'])
    def test_northern_reveal_before_open_air_trial(self):
        def hits(x,y,z):
            s=x+.5,y+1.62,z+.5;g=(94.5,124,744.5)
            v=[b-a for a,b in zip(s,g)];n=ceil(hypot(*v)*10)
            return [p for i in range(1,n) if self.at(*(p:=tuple(floor(s[j]+v[j]*i/n) for j in range(3)))) not in f.AIRLIKE]
        # An earlier high bend sees the rocky edge, not the final threshold.
        self.assertTrue(hits(109,123,730))
        if self.d['whiteout_stage']=='authored_volume':
            self.assertFalse(hits(103,122,742))
            self.assertFalse(hits(100,122,743))
            self.assertIn(f.FIRST_INSIDE,self.walk)
            for x in range(56,76):
                for z in range(728,761):
                    for y in (131,134,138):self.assertEqual(self.at(x,y,z),'air',(x,y,z))
            info=self.d['articuno_capstone']
            self.assertEqual(set(info['chamber_anchors']),{'holder','carrier','guardian','egg'})
            self.assertEqual(len(info['shelter_pockets']),3)
            for p in [*info['chamber_anchors'].values(),*info['shelter_pockets']]:self.assertIn(tuple(p),self.walk)
    def test_main_channel_does_not_flow_uphill(self):
        chain=[]
        for z in range(f.SEAM,f.DEPTH):
            x=round(f.linear(f.RIVER,z)[0]);chain.append(self.d['terrain'][z][x][2])
        self.assertNotIn(None,chain)
        self.assertTrue(all(a>=b for a,b in zip(chain,chain[1:])))

if __name__=='__main__':unittest.main()
