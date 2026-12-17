"""Independent exact dry recovery and safe exclusive switch compiler checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import sys
import unittest

import reedglass_gangboard as board

class Gangboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files,cls.report=board.build(*INPUTS)

    def mc(self,k):
        return self.files[f'data/{board.NS}/function/{k}.mcfunction'].decode()

    def test_native_both_existing_clay_catches_and_lower_travel(self):
        self.assertEqual(self.report['winch'],(1520,68,670))
        self.assertEqual(self.report['reserved_guardian'],[1499,69,673])
        self.assertEqual(self.report['states']['west']['options']['active']['level_detour_before'],12)
        self.assertEqual(self.report['states']['west']['options']['active']['level_path_in_mode'],4)
        self.assertIsNone(self.report['states']['east']['options']['active']['level_detour_before'])
        self.assertEqual(self.report['states']['east']['options']['active']['level_path_in_mode'],3)
        self.assertTrue(all(s['all_signed_routes_preserved'] and s['first_hit_board_from_winch'] for s in self.report['states'].values()))
        self.assertEqual({s['dry_pressure_return_with_plane_blocked_steps'] for s in self.report['states'].values()},{83})
        self.assertFalse(self.report['native_execution_verified'])

    def test_only_five_known_cells_physically_mutated(self):
        code='\n'.join(v.decode() for k,v in self.files.items() if k.endswith('.mcfunction'))
        writes=re.findall(r'setblock ((?:-?\d+ ){3})([^\n]+)',code)
        self.assertEqual(len(writes),10)
        self.assertEqual({tuple(map(int,r.split())) for r,_ in writes},set(self.report['mutation_air_cells']))
        self.assertEqual({m for _,m in writes},{'minecraft:dark_oak_planks keep','minecraft:air replace'})
        for text in ('summon ','teleport ',' tp ','forceload ','fill ','minecraft:water','damage ','effect ',
                     'loot ','give ','owzp_xp','owzp_pt','ocs_','ogp_'):
            self.assertNotIn(text,code)
        for state in ('west','east'):
            for x,y,z in board.LANES[state]['plates']:
                self.assertIn(f'if block {x} {y} {z} minecraft:dark_oak_planks run setblock',self.mc('stow/'+state))

    def test_switch_and_cleanup_fail_closed_preconditions(self):
        self.assertIn('set #armed owrg_ctl 0',self.mc('load'))
        self.assertIn('players add #laid owrg_ctl 0',self.mc('load'))
        self.assertIn('stow/quiet',self.mc('operator/disarm'))
        for k in ('west','east'):
            cmd=self.mc('choose/'+k)
            for guard in ('owz_realm=2','owpa_home=2','owzp_lv=3..10','OnGround:1b',
                          'dimension minecraft:overworld','owca_gate','owpa_gate','owrg_ctl matches 1'):
                self.assertIn(guard,cmd)
            for before in ('The gallery is occupied','winch is settling','Unsafe clearance','position cannot be confirmed'):
                self.assertLess(cmd.index(before),cmd.index('function '+board.NS+':stow/owned'))
            self.assertLess(cmd.index(':stow/owned'),cmd.index('setblock'))
            self.assertIn('#detent owrg_ctl 24',cmd)
        safety=self.mc('stow/quiet')
        self.assertIn('unless score #laid owrg_ctl matches 1..2',safety)
        for box in board.CLEAR_BOX.values():
            self.assertLess(safety.index(f'if entity @a[{box}]'),safety.index(':stow/owned'))
        self.assertIn('if score #detent owrg_ctl matches 1.. run scoreboard players remove',self.mc('tick'))

    def test_determinism_and_pins(self):
        with TemporaryDirectory() as t:
            d=Path(t);a=d/'a.zip';b=d/'b.zip'
            board.export(*INPUTS,a);board.export(*INPUTS,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            fake=d/'fake.json';fake.write_bytes(INPUTS[1].read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'Unreviewed exact Reedglass'):
                board.build(INPUTS[0],fake,INPUTS[2])

if __name__=='__main__':
    INPUTS=tuple(map(Path,sys.argv[1:]))
    if len(INPUTS)!=3:
        raise SystemExit('usage: test_reedglass_gangboard.py REEDGLASS_JOB PROOF HOSTED_REHEARSAL')
    unittest.main(argv=sys.argv[:1],verbosity=2)
