import os
from pathlib import Path
import unittest
from shore_pith_trial import bind,build,emit,NODES,STOCK,REQUEST,SHORE,COOK

ROOT=os.environ['ORIGINS_PITH_EVIDENCE']
REHEARSAL=os.environ['ORIGINS_PITH_REHEARSAL']

class ShorePith(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=bind(Path(ROOT),Path(REHEARSAL))
        cls.f=build(cls.p)

    def test_exact_geometry(self):
        self.assertEqual([39,42],self.p['bank_steps'])
        self.assertEqual([48,48],self.p['rear_steps'])
        self.assertEqual(emit(self.p),emit(self.p))

    def test_off_and_scope(self):
        f=self.f
        self.assertIn('set #armed '+SHORE+' 0',f['load'])
        self.assertIn('set #armed '+COOK+' 0',f['load'])
        self.assertNotIn('players set #west owxsh_due',f['load'])
        self.assertIn('function origins_canonical_arrival:pad/articuno',f['cook/eligible'])
        self.assertIn('owxsh_observed = @s owze_id',f['cook/eligible'])
        self.assertIn('owxsh_age matches 0..1',f['cook/fresh'])
        self.assertIn(f'players reset @a[scores={{{REQUEST}=1..}}]',f['tick'])
        self.assertEqual(5,f['wet'].count('minecraft:water[level=0]'))
        self.assertEqual(4,f['operator/place_plants'].count(' keep'))
        self.assertNotIn('setblock',f['tick'])
        for x in ('owrfish_','cobblemon:','fishing_bobber','give @s','experience add','owzf.qualified'):
            self.assertNotIn(x,'\n'.join(f.values()))

    def test_shared_native_claim(self):
        for k,*_ in NODES:
            h=self.f['hit/'+k]; n=self.f['node/'+k]; a=self.f['harvest/'+k]
            self.assertIn('on attacker if function origins_private_shore_pith:profile',n)
            self.assertIn('owxsh_until <= #clock owxsh_now',n)
            self.assertIn('owxsh_due <= #clock owxsh_now',n)
            self.assertLess(h.index('owxsh_due matches 1..'),h.index('harvest/'))
            self.assertIn(f'unless score #{k} owxsh_owner = @s owze_id',h)
            self.assertEqual(36,a.count('unless items entity @s'))
            self.assertLess(a.index('unless score @s owxsh_ok matches 1'),a.index('owxsh_due 600'))

    def test_exact_two_stock_atomic_with_rollback(self):
        a=self.f['cook/order']
        self.assertIn('clear @s '+STOCK+' 0',a)
        self.assertEqual(1,a.count('clear @s '+STOCK+' 2'))
        self.assertLess(a.index('owxsh_slot matches 1..36'),a.index('clear @s '+STOCK+' 2'))
        self.assertIn('owxsh_paid matches 2',a)
        for i in range(1,37):
            self.assertIn('custom_model_data=423245',self.f[f'cook/place/{i}'])
            self.assertIn('owxsh_paid matches 1',self.f[f'cook/rollback/{i}'])
            self.assertIn('custom_model_data=423245',self.f[f'cook/rollback/{i}'])

if __name__=='__main__':unittest.main()
