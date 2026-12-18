from pathlib import Path
import json
import os
import unittest
from private_cistern_buckler_maintenance import NS,ARMED,SHIELD,build,bundle,modifier

class Maintenance(unittest.TestCase):
    def test_wrong_pins_fail_closed(self):
        with self.assertRaisesRegex(ValueError,'exact consolidated'):
            build(b'world',b'buckler')
    @unittest.skipUnless(os.environ.get('BUCKLER_MAINTENANCE_BASE'),'exact optional inputs not supplied')
    def test_invariants_exact_reserve_mutation_and_no_mint(self):
        world=Path(os.environ['BUCKLER_MAINTENANCE_BASE']).read_bytes()
        buckler=Path(os.environ['BUCKLER_MAINTENANCE_OFFHAND']).read_bytes()
        p=build(world,buckler)
        self.assertEqual(bundle(world,buckler),bundle(world,buckler))
        def f(name):return p[f'data/{NS}/function/{name}.mcfunction']
        self.assertIn('owrh_uses3=0..12',f('scope'))
        self.assertIn('tag=owcb.issued',f('scope'))
        self.assertIn('function origins_professions:court/moltres',f('scope'))
        self.assertIn('set #armed owbm_gate 0',f('load'))
        self.assertIn(ARMED,f('scope'))
        v=f('maintain')
        self.assertIn('offhand '+SHIELD,v)
        self.assertLess(v.index('owbm_before matches 5..335'),v.index('owbm_q1 matches 4..'))
        self.assertLess(v.index('owbm_q1 matches 4..'),v.index('function '+NS+':modify'))
        self.assertLess(v.index('owbm_read = @s owbm_after'),v.index('owbm_paid run clear'))
        self.assertIn('clear @s minecraft:raw_copper',v)
        self.assertEqual(v.count('clear @s'),2)
        self.assertIn('quality:1',v.split('owbm_paid run clear')[1])
        self.assertIn('function '+NS+':rollback',v)
        for name in ('modify','restore'):
            self.assertIn('"minecraft:damage"',f(name))
            self.assertNotIn('minecraft:custom_data"',' '.join(f(name).split(' with ')[-1:]))
        self.assertEqual(json.loads(modifier(5))['components'],{'minecraft:damage':5})
        alltext='\n'.join(x for k,x in p.items() if k.endswith('.mcfunction'))
        for bad in ('item replace','xp add','give @s','owrp_3_black 1','owrh_uses3 12','setblock'):
            self.assertNotIn(bad,alltext)
