from io import BytesIO
import os
from pathlib import Path
from unittest import TestCase, skipUnless
from zipfile import ZipFile

from frostiron_recovery_order import (FUNC,G,DONE,DEBIT,CHECK,TIMBER,COST,RESTORE,WASTE,
                                     _private_functions,eligible,emit)

ORIGINAL = os.getenv('ORIGINS_PROVED_FROSTIRON')

class Recovery(TestCase):
    def test_tradeoff_and_reserve_thresholds(self):
        base=dict(armed=True,trained=True,at_forge=True,own_pick=True,used=False,
                  wear=0,timber=(1,2,1),ore=0,ingots=0)
        self.assertTrue(eligible(**base))
        self.assertTrue(eligible(**(base|dict(wear=2,ore=1,timber=(0,4,0)))))
        for change in (dict(armed=False),dict(trained=False),dict(at_forge=False),dict(own_pick=False),dict(used=True),
                       dict(wear=3),dict(wear=-1),dict(wear=True),dict(ore=2),dict(ingots=1),
                       dict(timber=(3,1,2)),dict(timber=(1,2,0)),dict(timber=(2,1,1)),
                       dict(timber=(True,2,1)),dict(timber=(0,-2,6))):
            with self.subTest(change=change):
                self.assertFalse(eligible(**(base|change)))
        self.assertEqual(RESTORE, 2*WASTE)
        self.assertEqual(COST,2)

    def test_exact_debit_before_repair_no_native_output_or_funding(self):
        order='\n'.join(_private_functions()['recovery/try'])
        self.assertLess(order.index(f'score #armed {G} matches 1'),order.index('bench/eligible'))
        self.assertLess(order.index('bench/eligible'),order.index(f'{DONE} matches 1'))
        self.assertLess(order.index('owner:$(owner)'),order.index(f'clear @s {TIMBER[2]} {COST}'))
        self.assertLess(order.index(f'{CHECK} matches 2..'),order.index(f'clear @s {TIMBER[2]} {COST}'))
        self.assertLess(order.index('owxfr_total matches 4..'),order.index(f'clear @s {TIMBER[2]} {COST}'))
        self.assertLess(order.index(f'{DEBIT} matches 2'),order.index(f'@s {DONE} = @s owze_id'))
        self.assertLess(order.index(f'@s {DONE} = @s owze_id'),order.index('add @s owxfi_uses 6'))
        self.assertEqual(order.count(' run give '),1)
        self.assertIn('owxfr_paid matches 1 run give @s minecraft:stick[custom_model_data=423211',order)
        for forbidden in ('xp add','summon ','setblock','origins_forge:','particle '):
            self.assertNotIn(forbidden,order)

    def test_unknown_pack_fails_closed(self):
        with self.assertRaises(ValueError):
            emit(b'wrong zip')

    @skipUnless(ORIGINAL, 'requires exact native-proved OFF source')
    def test_frozen_off_replacement_exact_edit_scope(self):
        raw=Path(ORIGINAL).read_bytes()
        self.assertEqual(emit(raw),emit(raw))
        with ZipFile(BytesIO(raw)) as old, ZipFile(BytesIO(emit(raw))) as new:
            changed = {k for k in old.namelist() if old.read(k)!=new.read(k)}
            extra = set(new.namelist())-set(old.namelist())
            self.assertEqual(changed, {'pack.mcmeta',*(FUNC+k+'.mcfunction' for k in ('load','bench/desk','bench/choose'))})
            self.assertEqual(extra, {'origins-frostiron-recovery.json',*(FUNC+k+'.mcfunction' for k in _private_functions())})
            load=new.read(FUNC+'load.mcfunction').decode()
            self.assertIn(f'scoreboard players set #armed {G} 0',load)
            self.assertNotIn(f'scoreboard players set #armed {G} 1',load)
            self.assertNotIn(f'players reset * {DONE}',load)
            choose=new.read(FUNC+'bench/choose.mcfunction').decode()
            self.assertLess(choose.index('scoreboard players get @s owze_id'),choose.index('recovery/try'))
            self.assertIn('matches 1 run function origins_private_frostiron:bench/smelt',choose)
            self.assertIn('matches 2 run function origins_private_frostiron:bench/repair',choose)
