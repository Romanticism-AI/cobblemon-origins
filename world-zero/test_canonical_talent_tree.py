import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from canonical_talent_tree import compile_functions, write, XP, NODES, NS, TRIGGER, REQUEST

class Talents(unittest.TestCase):
    def setUp(self):self.f=compile_functions()

    def test_dormant_gate_and_cleanup_never_reset_saved_branches_or_points(self):
        self.assertIn('scoreboard players set #talents owtal_gate 0',self.f['load'])
        self.assertIn('score #armed owca_gate matches 1',self.f['operator/arm'])
        self.assertIn('score #armed owpa_gate matches 1',self.f['operator/arm'])
        for k in ('load','operator/arm','operator/disarm','drop_requests'):
            self.assertNotIn('owzp_',self.f[k])
        self.assertIn('return run function '+NS+':drop_requests',self.f['tick'])
        self.assertIn('function origins_canonical_class:eligible/starter_slot_1 run scoreboard players reset',self.f['tick'])

    def test_existing_xp_curve_bounded_and_point_accounting(self):
        f=self.f['eligible']
        for i,low in enumerate(XP,1):
            high=XP[i]-1 if i<len(XP) else XP[-1]
            self.assertIn(f'owzp_lv matches {i} if score @s owzp_xp matches {low}..{high}',self.f['matches_curve'])
        self.assertIn('function origins_canonical_class:eligible/starter_slot_1',f)
        self.assertIn('owtal_sum = @s owzp_pt',f)
        self.assertIn('owtal_sum = @s owzp_lv',f)
        for n in NODES:
            self.assertIn(f'owzp_t{n} matches 0..2',f)
            self.assertIn(f'owzp_t{n} matches 1..2 unless score @s owzp_lv matches {n}..',f)
            self.assertIn(f'owzp_t{n} matches 1..2 run scoreboard players add @s owtal_sum 1',f)
        self.assertNotIn('owzp_xp 0..45',f)

    def test_all_eight_branches_debit_exactly_one_and_reject_replay(self):
        for n in NODES:
            for idx,b in enumerate(('a','b'),1):
                c=n*10+idx
                self.assertIn(f'{REQUEST} matches {c}',self.f['dispatch'])
                self.assertIn(f'/trigger {TRIGGER} set {c}',self.f['menu'])
                fn=self.f[f'choose/{n}/{b}']
                self.assertIn(f'function {NS}:eligible',fn)
                self.assertIn(f'{REQUEST} matches {c}',fn)
                self.assertIn(f'owzp_lv matches {n}..10',fn)
                self.assertIn('owzp_pt matches 1..9',fn)
                self.assertLess(fn.index(f'owzp_t{n} matches 0'),fn.index(f'owzp_t{n} {idx}\n'))
                self.assertEqual(1,fn.count('scoreboard players remove @s owzp_pt 1'))
                self.assertIn('No combat effect applied.',fn)
        self.assertTrue(self.f['request'].endswith(f'scoreboard players set @s {REQUEST} 0\n'))

    def test_pack_never_awards_xp_or_capabilities(self):
        f=''.join(self.f.values())
        for s in ('set @s owzp_xp ','set @s owzp_lv ','set @s owzp_slot','add @s owzp_pt ',
                  'give @','damage @','loot ','summon ','owzc_','ocs_'):
            self.assertNotIn(s,f)
        with TemporaryDirectory() as d:
            path=Path(d)/'x.zip';write(path)
            with ZipFile(path) as z:
                report=json.loads(z.read('origins-talent-policy.json'))
                self.assertFalse(report['combat_effects'])
                self.assertFalse(report['armed_on_load'])
                self.assertEqual(list(NODES),report['choice_levels'])

if __name__=='__main__':unittest.main()
