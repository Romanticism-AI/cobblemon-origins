"""Isolated offline layout, per-player transition and native source contract checks."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import fulgar_grounding as pack
ARGS=None


class Fulgar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if ARGS is not None:
            cls.audit=pack.verify(*ARGS)
        cls.files=pack.build()

    def require_geometry(self):
        if ARGS is None:
            self.skipTest('run this test file directly with the pinned MASK, JOB, and PROOF')

    def function(self,name):
        return self.files[f'data/{pack.NS}/function/{name}.mcfunction']

    def test_exact_existing_stations_both_return_states_and_reserved_guardian(self):
        self.require_geometry()
        a=self.audit
        self.assertEqual(a['ports']['intake']['feet'],[2381,113,227])
        self.assertEqual(a['stations']['court']['anchor'],(2402,115,219))
        self.assertEqual(a['ports']['release']['feet'],[2417,113,227])
        self.assertEqual(a['reserved_guardian'],(2426,113,227))
        self.assertNotIn(list(a['reserved_guardian']),[b['feet'] for b in a['ports'].values()])
        self.assertGreater(a['retreat_inside_steps_when_encounter_gate_blocked'],0)
        self.assertTrue(a['both_catwalks_reachable_with_freight_closed'])
        self.assertFalse(a['active_by_default'] or a['changes_world_blocks'] or a['grants_rewards'])

    def test_per_player_order_wrong_choice_retry_and_no_replay_effect(self):
        step2=0
        step,text=pack.transition(0,'release')
        self.assertEqual(step,0)
        self.assertIn('Load Bay',text)
        step,_=pack.transition(step,'intake')
        self.assertEqual(step,1)
        step,text=pack.transition(step,'bypass')
        self.assertEqual(step,1)
        self.assertIn('Ground Bus',text)
        self.assertIn('unchanged',text)
        step,text=pack.transition(step,'release')
        self.assertEqual(step,1)
        self.assertIn('Conductor Court',text)
        step,_=pack.transition(step,'ground')
        self.assertEqual(step,2)
        self.assertEqual(step2,0)
        step,text=pack.transition(step,'release')
        self.assertEqual(step,3)
        self.assertIn('does not clear',text)
        for key in pack.PORTS:
            self.assertEqual(pack.transition(step,key),(3,pack.COMPLETE))

    def test_scope_order_default_off_abort_and_kind_of_entity(self):
        all_mc='\n'.join(v for k,v in self.files.items() if k.endswith('.mcfunction'))
        for unwanted in ('setblock ', 'fill ', 'forceLoad ', 'forceload ', ' tp ', 'teleport ', 'give ',
                         'experience ', 'loot ', 'pokegive ', 'spawnpoint ', 'summon minecraft:husk', 'summon cobblemon:'):
            self.assertNotIn(unwanted,all_mc)
        self.assertIn(pack.NS+':operator/disarm',self.function('load'))
        self.assertIn('scoreboard players set #armed ofrw_ctl 0',self.function('operator/disarm'))
        self.assertIn('unless score #armed ofrw_ctl matches 1 run return run',self.function('tick'))
        for key,(_,_,_,_,expected) in pack.PORTS.items():
            press=self.function('press/'+key)
            for gate in ('owca_gate','owpa_gate','ofrw_ctl'):
                self.assertIn(f'unless score #armed {gate} matches 1 run return 0',press)
            self.assertIn('owz_realm=2,owpa_home=2',press)
            self.assertIn('owzp_lv=6..,owca_death=0',press)
            self.assertIn('gamemode=adventure',press)
            self.assertIn('unless dimension minecraft:overworld',press)
            self.assertIn(f'unless function {pack.NS}:geometry/{key}',press)
            self.assertIn('distance=..1.7',press)
            self.assertTrue(press.startswith('advancement revoke @s only'))
            event=self.function('event/'+key)
            self.assertIn('matches 3 run return run tellraw @s',event)
            if expected is None:
                self.assertNotIn('scoreboard players set',event)
            else:
                self.assertIn(f'unless score @s ofrw_step matches {expected} run return run function',event)
                self.assertIn(f'scoreboard players set @s ofrw_step {expected+1}',event)
            f=self.function('maintain/'+key)
            self.assertIn('type=minecraft:interaction',f)
            self.assertIn('summon minecraft:text_display',f)
            self.assertIn('alignment:"center"',f)
        active_lines=[x for x in all_mc.splitlines() if x.startswith('scoreboard players set @s ')]
        self.assertEqual(set(active_lines),{f'scoreboard players set @s ofrw_step {n}' for n in (1,2,3)})

    def test_tamper_rejected_and_pack_byte_reproducibility(self):
        self.require_geometry()
        mask,job,proof=ARGS
        with TemporaryDirectory() as root:
            directory=Path(root)
            bad=directory/'bad.json'
            bad.write_bytes(proof.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'exact reviewed canonical'):
                pack.verify(mask,job,bad)
            a,b=directory/'a.zip',directory/'b.zip'
            pack.export(*ARGS,a)
            pack.export(*ARGS,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())


if __name__=='__main__':
    ARGS=tuple(Path(p) for p in sys.argv[1:])
    if len(ARGS)!=3:raise SystemExit('usage: test_fulgar_grounding.py MASK JOB PROOF')
    unittest.main(argv=[sys.argv[0]],verbosity=2)
