import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from private_priest_aid import build as base
from private_priest_aid_talent import CHOICE,GATE,ROOT,content,export


class PriestTalent(TestCase):
    def setUp(self):
        path=os.getenv('ORIGINS_ARRIVAL_PROOF')
        if not path:self.skipTest('exact Stillwing arrival fixture required')
        self.proof=Path(path)
        self.baseline=base(self.proof)
        self.data=content(self.proof)

    def fn(self,key):
        return self.data[ROOT+key+'.mcfunction']

    def test_exact_same_access_consent_selection_and_native_heal(self):
        for name in ('scope','tick','clear','player','recipient','volunteer','withdraw'):
            self.assertEqual(self.fn(name),self.baseline[ROOT+name+'.mcfunction'])
        self.assertEqual(self.fn('apply').count('effect give @s minecraft:instant_health 1 0 true'),1)
        self.assertLess(self.fn('apply').index(':recipient'),self.fn('apply').index('effect give'))
        self.assertLess(self.fn('apply').index('effect give'),self.fn('apply').index(':talent4/ward'))
        self.assertIn('owpy_consent matches 1..',self.fn('recipient'))
        self.assertIn('if score #eligible owpy_ok matches 1 as @a[distance=..3',self.fn('cast'))
        self.assertIn('score @s owzp_t4 matches 1..2',self.fn('talent4/select'))
        self.assertIn('score @s owzp_lv matches 4..10',self.fn('talent4/select'))
        self.assertIn('origins_canonical_talents:eligible',self.fn('talent4/select'))
        self.assertIn('score @s owzp_class matches 5',self.fn('talent4/select'))

    def test_exact_branch_tradeoff_and_fail_closed_order(self):
        arm=self.fn('talent4/arm');load=self.fn('load');ward=self.fn('talent4/ward')
        self.assertIn(f'#armed {GATE} 0',load)
        self.assertIn('#talents owtal_gate matches 1',arm)
        self.assertIn('if entity @s[nbt={active_effects:[{id:"minecraft:resistance"}]}] run return 0',ward)
        self.assertIn(f'#aid {CHOICE} matches 1',ward)
        self.assertIn('effect give @s minecraft:resistance 2 0 true',ward)
        cast=self.fn('cast')
        self.assertLess(cast.index('No wounded volunteer'),cast.index('@s owpy_cool 200'))
        self.assertLess(cast.index('owpy_cool 200'),cast.index('owpy_cool 150'))
        self.assertIn(f'unless score #effect owpy_ok matches 1 run scoreboard players set #aid {CHOICE} 0',cast)
        self.assertEqual(cast.count(f'scoreboard players set #aid {CHOICE} 0'),2)
        extended=''.join(self.fn(k) for k in ('talent4/arm','talent4/select','talent4/ward','talent4/disarm'))
        self.assertFalse(any(t in extended for t in ('experience add','damage ','advancement grant','effect clear','give @a','give @p')))

    def test_frostpine_talent_reuses_field_consent_and_geometry(self):
        field=content(self.proof,frostpine_field=True)
        original=base(self.proof,frostpine_field=True)
        f=lambda n:field[ROOT+n+'.mcfunction']
        for name in ('scope','tick','recipient','volunteer','withdraw'):
            self.assertEqual(f(name),original[ROOT+name+'.mcfunction'])
        self.assertIn('origins_canonical_drills:world',f('talent4/arm'))
        self.assertIn('origins_canonical_drills:geometry/witness',f('talent4/arm'))
        self.assertIn('x=-1294.5,y=105,z=-446.5,distance=..1.35',f('scope'))
        self.assertLess(f('cast').index('geometry/witness'),f('cast').index(':talent4/select'))
        self.assertLess(f('apply').index('effect give @s minecraft:instant_health'),f('apply').index(':talent4/ward'))
        self.assertLess(f('cast').index('owpy_cool 200'),f('cast').index('owpy_cool 150'))
        with self.assertRaisesRegex(ValueError,'historical'):
            content(self.proof,frostpine_field=True,historical_replay=True)

    def test_wrong_proof_does_not_create_even_empty_pack(self):
        with TemporaryDirectory() as name:
            root=Path(name)
            wrong=root/'bad.json';wrong.write_text('{}')
            with self.assertRaises(ValueError):export(wrong,root/'bad.zip')
            self.assertFalse((root/'bad.zip').exists())
            for n in ('one','two'):export(self.proof,root/f'{n}.zip')
            self.assertEqual((root/'one.zip').read_bytes(),(root/'two.zip').read_bytes())
