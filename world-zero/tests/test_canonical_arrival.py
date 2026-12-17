import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import canonical_arrival as a


class TerrainAndBinding(unittest.TestCase):
    def setUp(self):
        self.doc={'chunks':[dict(cx=0,cz=0,columns=[
            [x,z,62,62,'polished_tuff'] for x in (3,4,5) for z in (3,4,5)])]}
        self.floor=a.proof(self.doc,(4,63,4))
        self.info={r:dict(code=t[0],label=t[1],anchor=t[4],yaw=t[5],pad=self.floor)
                   for r,t in a.REALMS.items()}
        self.files=a.pack(self.info,dict(anchor=a.ARCHIVE,pad=self.floor))

    def cmd(self,path):
        return self.files[f'data/{a.NS}/function/{path}.mcfunction']

    def test_clearance_and_full_floor(self):
        self.assertEqual(len(self.floor),9)
        self.doc['chunks'][0]['columns'].append([4,4,64,64,'stone'])
        with self.assertRaisesRegex(ValueError,'Unsafe pad'):
            a.proof(self.doc,(4,63,4))

    def test_choice_only_commits_after_move(self):
        for r,v in self.info.items():
            fn=self.cmd('choose/'+r)
            self.assertIn('owz_realm matches 0',fn)
            self.assertIn('distance=..6',fn)
            self.assertLess(fn.index('move/'+r),fn.index(f'players set @s owz_realm {v["code"]}'))
            self.assertIn('owca_move matches 1',self.cmd('move/'+r))
            self.assertIn('run spawnpoint @s',self.cmd('move/'+r))
            self.assertIn(f'owz_realm matches {v["code"]}',self.cmd('respawn/'+r))
            self.assertIn('loaded',self.cmd('pad/'+r))

    def test_no_load_activation_or_stale_trigger(self):
        load=self.cmd('load')
        self.assertIn('#armed owca_gate 0',load)
        self.assertNotIn('reset * owz_realm',load)
        self.assertIn('reset * owca_input',load)
        self.assertNotIn('forceload','\n'.join(self.files.values()))
        self.assertIn('minecraft:overworld',self.cmd('player/input'))
        self.assertIn('DeathTime:0s',self.cmd('player/tick'))
        self.assertIn('setworldspawn',self.cmd('operator/set_entry_spawn'))


if __name__=='__main__':
    unittest.main()
