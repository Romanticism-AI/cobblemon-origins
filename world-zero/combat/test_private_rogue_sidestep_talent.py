from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import os

from private_rogue_sidestep import build as base
from private_rogue_sidestep_talent import PREFIX,content,export


class RogueTalent(TestCase):
    def setUp(self):
        proof=os.getenv('ORIGINS_ARRIVAL_PROOF')
        if not proof:self.skipTest('exact Stillwing arrival proof required')
        self.proof=Path(proof)
        self.before=base(self.proof)
        self.after=content(self.proof)

    def fn(self,n):return self.after[PREFIX+n+'.mcfunction']

    def test_swept_path_admission_and_direction_preserved(self):
        for name in ('scope','body','column','path/left','path/right','tick','player'):
            self.assertEqual(self.before[PREFIX+name+'.mcfunction'],self.fn(name))
        for direction,positive in (('left',''),('right','-')):
            original=self.fn('path/'+direction).splitlines()
            short=self.fn('talent4/short/'+direction).splitlines()
            self.assertEqual(short[:-1],original[:6])
            self.assertIn('^'+positive+'0.625 ^ ^',self.fn('talent4/move/'+direction))
            self.assertLess(self.fn('talent4/move/'+direction).index('solid ground'),self.fn('talent4/move/'+direction).index('teleport @s'))
            self.assertIn('score @s owzp_t4 matches 1',self.fn('talent4/move/'+direction))
            self.assertIn('^'+positive+'1 ^ ^',self.fn('cast/'+direction))

    def test_branch_cooldown_needs_success_and_canonical_owned_choice(self):
        self.assertIn('owrs4_gate 0',self.fn('load'))
        select=self.fn('talent4/select')
        for gate in ('owzp_lv matches 4..10','owzp_class matches 2','origins_canonical_talents:eligible',
                     'owzp_t4 matches 1..2'):
            self.assertIn(gate,select)
        for side in ('left','right'):
            for fn,cd in [('cast/',90),('talent4/move/',55)]:
                command=self.fn(fn+side)
                self.assertLess(command.index('owst_move matches 1'),command.index(f'owst_cd {cd}'))
                self.assertNotIn('effect give',command)
                self.assertNotIn('experience add',command)

    def test_bad_lineage_emits_no_pack_and_repeat_is_exact(self):
        with TemporaryDirectory() as n:
            d=Path(n)
            bad=d/'bad';bad.write_text('{}')
            with self.assertRaises(ValueError):export(bad,d/'new.zip')
            self.assertFalse((d/'new.zip').exists())
            export(self.proof,d/'a.zip');export(self.proof,d/'b.zip')
            self.assertEqual((d/'a.zip').read_bytes(),(d/'b.zip').read_bytes())
