import unittest
from frostiron_training import FACES,PICK,STORE,build,stock

class FrostironTraining(unittest.TestCase):
    def setUp(self):self.f=build()
    def test_scope_and_owner_only_macro(self):
        f=self.f
        for key in ('owxmf_west','owxmf_lee','owxmf_upper','owxmp_given'):
            self.assertIn(f'score @s {key} = @s owze_id',f['profile'])
        self.assertIn('origins_private_forge_shelf:attempt/verified_work',f['bench/eligible'])
        self.assertIn('owxfi_first = @s owze_id',f['bench/choose'])
        self.assertIn('owxfi_first matches 1..',f['init'])
        self.assertIn('set @s owxfi_uses 18',f['init'])
        self.assertIn(f'storage {STORE} item.owner int 1 run scoreboard players get @s owze_id',f['bench/choose'])
        self.assertNotIn('function origins_forge:', ''.join(f.values()))
        self.assertNotIn('origins_forge:{', ''.join(f.values()))
        self.assertIn('owner:$(owner)',stock('ore'))
        self.assertIn('owner:$(owner)',stock('ingot'))
        self.assertIn('custom_model_data=423215',PICK)

    def test_native_harvest_does_not_debit_on_full_depleted_or_foreign(self):
        for key,*_ in FACES:
            hit=self.f['hit/'+key]; node=self.f['node/'+key]; harvest=self.f['harvest/'+key]
            self.assertIn('on attacker',node)
            self.assertIn('distance=..0.78',hit)
            self.assertIn(f'unless score #{key} owxfi_owner = @s owze_id',hit)
            self.assertLess(hit.index('owxfi_due matches 1..'),hit.index('harvest/'))
            self.assertLess(hit.index('owxfi_hits matches 2'),hit.index('owxfi_hits 1'))
            self.assertLess(harvest.index('owxfi_placed matches 1'),harvest.index('owxfi_uses 3'))
            self.assertLess(harvest.index('owxfi_uses 3'),harvest.index('owxfi_due 800'))
            self.assertIn('owxfi_until <= #clock owxfi_now',node)
        self.assertEqual(36,self.f['deliver/ore'].count('unless items entity @s'))

    def test_same_transaction_forge_rollback_and_repair_cap(self):
        f=self.f; order=f['bench/smelt']; repair=f['bench/repair']
        self.assertIn('clear @s '+stock('ore')+' 0',order)
        self.assertEqual(1,order.count('clear @s '+stock('ore')+' 2'))
        self.assertLess(order.index('owxfi_slot matches 1..36'),order.index('clear @s '+stock('ore')+' 2'))
        self.assertIn('owxfi_paid matches 2',order)
        self.assertIn('Keep this Ingot',order)
        for i in range(1,37):
            self.assertIn('owxfi_paid matches 1',f['bench/undo/'+str(i)])
        self.assertLess(repair.index('owxfi_uses matches 0..10'),repair.index('clear @s '+stock('ingot')+' 1'))
        self.assertLess(repair.index('owxfi_paid matches 1'),repair.index('owxfi_uses 8'))
        self.assertLess(order.index('owxfi_count matches 2..'),order.index('owxfi_slot 0'))
        self.assertIn('owxfi_age matches 0..1',f['bench/choose'])
        self.assertIn('scoreboard players reset * owxfi_order',f['load'])
        self.assertNotIn('owxfi_due 0',f['load'])

if __name__=='__main__':unittest.main()
