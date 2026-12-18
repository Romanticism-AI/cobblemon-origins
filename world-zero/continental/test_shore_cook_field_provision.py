from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import os
import unittest
from shore_cook_field_provision import BASE,CAKE,NS,P,bundle,build,digest

class FieldProvision(unittest.TestCase):
    def test_wrong_source_fails_before_open(self):
        with self.assertRaisesRegex(ValueError,'exact previously played'):
            build(b'earlier shore candidate')
    @unittest.skipUnless('EXACT_COOK_PRACTICE' in os.environ,'exact practice input not supplied')
    def test_no_free_award_and_refusals_before_debit(self):
        raw=Path(os.environ['EXACT_COOK_PRACTICE']).read_bytes()
        self.assertEqual(digest(raw),BASE)
        f=build(raw); self.assertEqual(bundle(raw),bundle(raw))
        def txt(name):return f[P+name+'.mcfunction'].decode()
        order=txt('field/exchange')
        self.assertIn('function '+NS+':field/scope',order)
        self.assertIn(CAKE,order)
        self.assertIn('owxsh_pract matches 1..3',txt('field/scope'))
        self.assertIn('owxsh_observed = @s owze_id',txt('field/scope'))
        self.assertIn('minecraft:tuff',txt('field/scope'))
        self.assertLess(order.index('already have Water Breathing'),order.index('effect give'))
        self.assertLess(order.index('owcp_due > #clock'),order.index('effect give'))
        self.assertLess(order.index('owcp_count matches 1..'),order.index('effect give'))
        self.assertLess(order.index('owcp_ok matches 1'),order.index('owcp_paid run clear'))
        self.assertIn(CAKE+' 1',order)
        self.assertLess(order.index('owcp_paid matches 1'),order.index('owcp_due 900'))
        self.assertIn('effect clear @s minecraft:water_breathing',txt('field/rollback'))
        self.assertNotIn('owcp_due',txt('operator/disarm_field_provision'))
        self.assertIn('operator/disarm_field_provision',txt('load'))
        self.assertIn('set #armed owcp_gate 0',txt('operator/disarm_field_provision'))
        with ZipFile(BytesIO(raw)) as orig:
            changes=[n for n in orig.namelist() if orig.read(n)!=f[n]]
            self.assertEqual(sorted(changes),[P+'load.mcfunction',P+'tick.mcfunction'])
        commands='\n'.join(v.decode() for k,v in f.items() if k.startswith(P+'field/'))
        for illegal in ('item replace','xp add','setblock','summon','owrfish','owxsh_pract 1','give @s minecraft:bread'):
            self.assertNotIn(illegal,commands)
