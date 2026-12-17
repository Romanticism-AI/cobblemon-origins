"""Exact artifacts and physical route acceptance for the new Articuno sector."""
from math import ceil,floor,hypot
import os
from pathlib import Path
import unittest

import shelterwood_sector as s

class ShelterwoodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base=Path(os.environ['STILLWING_GEOMETRY'])
        zipfile=Path(os.environ['STILLWING_PUBLISHED_ZIP'])
        cls.base,proof=s.audit_source(base,zipfile,not bool(os.environ.get('STILLWING_REVISED')))
        art=os.environ.get('MORAINE_DUNGEON')
        cls.data=s.generate(cls.base,s.load_dungeon(Path(art)) if art else None,proof)
        cls.reached=s.walk(cls.data)
        at,_=s.voxels(cls.data);cls.at=staticmethod(at)

    def test_existing_zip_and_built_spawn_are_preserved(self):
        self.assertEqual(self.data['base_provenance']['zip_columns'],81920)
        self.assertEqual(self.data['terrain'][:256],self.base['terrain'])
        self.assertEqual(self.data['blocks'][:len(self.base['blocks'])],self.base['blocks'])
        self.assertTrue(all(z>=256 for x,y,z,m in self.data['blocks'][len(self.base['blocks']):]))
        self.assertEqual(self.data['realms'],self.base['realms'])
        self.assertEqual(self.data['realms']['articuno']['anchor'],[158,112,116])
        self.assertEqual(self.data['width']*self.data['depth'],138240)

    def test_seam_paths_and_public_dungeon_threshold(self):
        self.assertIn((93,81,256),self.reached)
        for key in s.CUTS:
            bad=[(x,y+1,z) for x,z,y in self.data['routes'][key] if (x,y+1,z) not in self.reached]
            self.assertFalse(bad,key)
        for id in ('frostpine_hollow','meltwater_bank','moraine_intake'):
            obj=self.data['sites'][id]
            self.assertIn((obj['x'],obj['feet_y'],obj['z']),self.reached,id)
        self.assertGreaterEqual(self.reached[145,73,385],280)
        if self.data['dungeon_status']=='authored_volume':
            self.assertIn((145,73,386),self.reached)
            for z in range(386,392):
                for x in range(143,148):
                    self.assertNotIn(self.at(x,78,z),s.AIRLIKE|{'water'})

    def test_intake_visible_at_player_eye(self):
        for x,y,z in ((124,75,362),(132,75,371),(138,74,377)):
            start=(x+.5,y+1.62,z+.5);target=(145.5,75,384.5)
            u=tuple(b-a for a,b in zip(start,target));n=ceil(hypot(*u)*12)
            for i in range(1,n):
                p=tuple(floor(start[j]+u[j]*i/n) for j in range(3))
                self.assertIn(self.at(*p),s.AIRLIKE,(x,y,z,p))
        for x in range(143,148):
            self.assertIn(self.at(x,73,385),s.AIRLIKE)
            self.assertIn(self.at(x,74,385),s.AIRLIKE)

    def test_geological_and_content_proofs(self):
        d=self.data
        wet=[]
        for z in range(256,432):
            x=round(s.interp(s.RIVER,z)[0])
            wet.append(d['terrain'][z][x][2])
        self.assertTrue(all(v is not None for v in wet))
        self.assertTrue(all(a>=b for a,b in zip(wet,wet[1:])))
        self.assertEqual(wet[0],66);self.assertEqual(wet[-1],59)
        objective=d['articuno_sector']
        self.assertEqual(len(objective['resources']),3)
        trail={(x,z) for name in s.CUTS for x,z,y in d['routes'][name]}
        for res in objective['resources']:
            x,y,z=res['block']
            self.assertEqual(self.at(x,y,z),'spruce_log')
            self.assertNotIn((x,z),trail)
            self.assertIn(tuple(res['use_from']),self.reached)
        for hunt in objective['hunts']:
            self.assertGreaterEqual(len(hunt['cells']),8)
            self.assertEqual(hunt['status'],'geometry_ready_no_spawns')
            for x,y,z in hunt['cells']:
                self.assertIn((x,y,z),self.reached)
                self.assertFalse(any((x+u,z+v) in trail for u in (-1,0,1) for v in (-1,0,1)))

if __name__=='__main__':unittest.main()
