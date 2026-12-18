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
        self.assertNotIn('forceload add',load)
        self.assertIn('function origins_canonical_arrival:ticket/release',load)
        self.assertNotIn('forceload',self.cmd('tick'))
        self.assertIn('@a[gamemode=adventure]',self.cmd('tick'))
        self.assertIn('minecraft:overworld',self.cmd('player/input'))
        self.assertIn('DeathTime:0s',self.cmd('player/tick'))
        self.assertIn('setworldspawn',self.cmd('operator/set_entry_spawn'))

    def test_respawn_waits_for_return_to_life_on_the_modern_source(self):
        tick=self.cmd('player/tick')
        terminal=tick.splitlines()[-1]
        self.assertEqual(terminal,a.RESPAWN_DISPATCH)
        self.assertIn('owca_death matches 1.. if entity @s[nbt={DeathTime:0s}]',terminal)
        self.assertIn('unless entity @s[nbt={Health:0.0f}]',terminal)
        for realm in a.REALMS:
            entry=self.cmd('respawn/'+realm)
            self.assertLess(entry.index('move/'+realm),entry.index('owca_death 0'))
            self.assertIn('owz_entry_safe 80',self.cmd('move/'+realm))
            self.assertNotIn('Health:',self.cmd('choose/'+realm))

    def test_bounded_pads_and_existing_operator_tickets(self):
        a0={'anchor':(0,62,0),'pad':[(-1,61,-1,'stone'),(0,61,0,'stone'),(1,61,1,'stone')]}
        self.assertEqual(a.ticket_origins({},a0),[(-16,-16),(0,0)])
        cmd=self.cmd('operator/preload')
        self.assertLess(cmd.index('if entity @a'),cmd.index('ticket/take/0'))
        claim=self.cmd('ticket/take/0')
        self.assertLess(claim.index('forceload query'),claim.index('#seen owca_ticket matches 1'))
        self.assertLess(claim.index('#seen owca_ticket matches 1'),claim.index('forceload add'))
        self.assertIn('store success score #pad0 owca_ticket',claim)
        release=self.cmd('ticket/release')
        self.assertIn('if score #pad0 owca_ticket matches 1 in minecraft:overworld run forceload remove',release)
        self.assertIn('ticket/release',self.cmd('operator/disarm'))
        self.assertNotIn('forceload remove all',release)
        self.assertNotIn('#armed owca_gate 1',cmd)


if __name__=='__main__':
    unittest.main()
