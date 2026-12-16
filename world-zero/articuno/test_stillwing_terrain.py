"""Pure and integrated Stillwing acceptance checks; not client approval."""
import os
from pathlib import Path
import unittest
import stillwing_terrain as s

class StillwingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        arch=os.getenv('STILLWING_ARCHITECTURE')
        cls.data=s.generate(s.load_module(Path(arch)) if arch else None)
        cls.at=staticmethod(s.read_voxels(cls.data))
        cls.walk=s.paths(cls.data)
    def test_stage_is_not_a_placeholder(self):
        self.assertEqual(self.data['title'],'Stillwing Sanctuary')
        self.assertEqual((self.data['width'],self.data['depth']),(320,256))
        for realm in ('zapdos','moltres'):
            self.assertEqual(self.data['realms'][realm],{'status':'planned'})
        self.assertEqual(self.data['realms']['articuno']['status'],
                         'built' if self.data['authored_architecture'] else 'terrain_only')
        self.assertFalse(self.data['return_deck'])
    def test_respawn_pad_floor_and_headroom(self):
        at=self.at;sx,sy,sz=s.SPAWN
        for x in range(sx-1,sx+2):
            for z in range(sz-1,sz+2):
                self.assertNotIn(at(x,sy-1,z),s.AIRLIKE|{'water','blue_ice','packed_ice'})
                for y in (sy,sy+1,sy+2,sy+3):
                    self.assertIn(at(x,y,z),s.AIRLIKE)
        self.assertEqual(s.SPAWN,tuple(self.data['realms']['articuno']['anchor']))
    def test_hydrograph_descends_from_ice_to_stream(self):
        terrain=self.data['terrain']
        wet=[]
        for z in range(95,s.DEPTH):
            x=round(s.section(s.THALWEG,z)[0]);wet.append(terrain[z][x][2])
        self.assertTrue(all(x is not None for x in wet))
        self.assertTrue(all(a>=b for a,b in zip(wet,wet[1:])))
        self.assertGreater(wet[0]-wet[-1],10)
        self.assertIn(terrain[65][round(s.section(s.THALWEG,65)[0])][1],('blue_ice','packed_ice'))
        self.assertGreater(max(c[0] for row in terrain for c in row)-min(c[0] for row in terrain for c in row),70)
    def test_real_route_headroom_without_jump_or_teleport(self):
        for k,route in self.data['routes'].items():
            self.assertFalse([(x,z,y) for x,z,y in route if (x,y+1,z) not in self.walk],k)
        for key,v in self.data['sites'].items():
            coords=(v['x'],v['feet_y'],v['z'])
            self.assertIn(coords,self.walk,(key,coords))
        self.assertGreaterEqual(self.walk[96,82,223],150)
        self.assertGreaterEqual(self.walk[93,99,85],85)
        if self.data['authored_architecture']:
            for name,coords in [('West entrance',(143,112,113)),('South entrance',(159,112,130))]:
                self.assertIn(coords,self.walk,name)
    def test_five_authored_eye_positions_have_ground(self):
        at=self.at
        for c in self.data['cameras']:
            x,y,z=c['feet']
            self.assertIn((x,y,z),self.walk,c['label'])
            self.assertNotIn(at(x,y-1,z),s.AIRLIKE|{'water'})
            self.assertIn(at(x,y+1,z),s.AIRLIKE)
        if self.data['authored_architecture']:
            focal=self.data['cameras'][2]
            x,y,z=focal['feet']
            xyz,block=s.first_opaque(at,(x+.5,y+1.62,z+.5),focal['toward'])
            self.assertEqual((self.data['realms']['articuno']['yaw'],self.data['realms']['articuno']['pitch']),(-108,-10))
            self.assertIn(block,{'light_blue_stained_glass','blue_ice','packed_ice'},(xyz,block))
        # First daylight look has no degenerate buried point.
        self.assertTrue(s.ray(at,(115.5,93.62,193.5),(131,91,231)))

if __name__=='__main__':unittest.main()
