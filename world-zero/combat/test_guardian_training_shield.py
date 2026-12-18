from io import BytesIO
from pathlib import Path
import os
import unittest
from zipfile import ZipFile
from private_guardian_training_shield import NS,build,shield_bytes

class TrainingShield(unittest.TestCase):
    def test_wrong_fixture_fails(self):
        with self.assertRaisesRegex(ValueError,'outside the exact'):
            shield_bytes(b'not the pinned world')
    @unittest.skipUnless('GUARDIAN_SIX_EXACT' in os.environ,'requires exact disposable fixture')
    def test_stock_capacity_and_replay_order(self):
        src=Path(os.environ['GUARDIAN_SIX_EXACT']).read_bytes()
        f=build(src)
        def fn(name): return f[f'data/{NS}/function/{name}.mcfunction']
        order=fn('order')
        self.assertIn('set #armed owgb_gate 0',fn('load'))
        for key in ('owzp_class=6','owzp_lv=2','owzp_xp=1','owzp_t2=1','owxw_r1=2'):
            self.assertIn(key,fn('scope'))
        self.assertLess(order.index('tag=owgb.issued'),order.index('clear @s'))
        self.assertIn('owgb_qty matches 3..',order)
        self.assertIn('owgb_q1 matches 1..',order)
        self.assertLess(order.index('owgb_slot matches 1..36'),order.index('store result score @s owgb_paid'))
        debit=order[order.index('store result score @s owgb_paid'):]
        self.assertEqual(debit.count('clear @s'),1)
        self.assertIn('quality:1}}] 1',debit)
        self.assertLess(debit.index('/rollback') if '/rollback' in debit else debit.index(':rollback'),
                        debit.index('tag @s add owgb.issued'))
        for i in range(1,37):
            self.assertIn('with minecraft:shield 1',fn(f'place/{i}'))
            self.assertIn(f'owgb_slot matches {i} ',fn('rollback'))
        with ZipFile(BytesIO(shield_bytes(src))) as z:
            self.assertFalse(any('origins_canonical' in member for member in z.namelist()))
        self.assertEqual(shield_bytes(src),shield_bytes(src))
