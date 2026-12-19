import unittest
from private_cistern_buckler import build,NS,MODEL,SLOTS
class Buckler(unittest.TestCase):
    def setUp(self):
        self.f=build({'code':3,'anchor':(-896,104,673),'pad':[None]*9})
    def test_scope_off_paid_authentic(self):
        self.assertIn('#armed owcb_gate 0',self.f['load'])
        for marker in ('owxw_r3=4','owzp_lv=3..','owrp_3_black=1..','court/moltres','distance=..1.25'):
            self.assertIn(marker,self.f['eligible'])
        order=self.f['order']
        self.assertIn('423232',order); self.assertIn('owcb.issued',order)
        self.assertNotRegex(order,r'\b(experience|loot|give)\b')
        self.assertEqual(order.count('custom_model_data=423233'),6)
        self.assertLess(order.index('owcb_qty matches 4..'),order.index('function '+NS+':place/1'))
    def test_exact_slot_payment_and_rollback(self):
        order=self.f['order']
        self.assertLess(order.index(':place/1'),order.index('owcb_paid run clear'))
        self.assertLess(order.index('owcb_paid matches 1'),order.rindex('tag @s add'))
        rollback=self.f['rollback']
        for i,slot in enumerate(SLOTS,1):
            self.assertIn(f'unless items entity @s {slot} * store success',self.f[f'place/{i}'])
            self.assertIn(f'with minecraft:shield[custom_model_data={MODEL}',self.f[f'place/{i}'])
            self.assertIn(f'owcb_slot matches {i} if items entity @s {slot} minecraft:shield[custom_model_data={MODEL}',rollback)
    def test_optional_player_quote_and_order_share_fail_closed_checks(self):
        offer=build({'code':3,'anchor':(-896,104,673),'pad':[None]*9},player_offer=True)
        self.assertNotIn('offer',self.f)
        self.assertIn('owcb_order=2',offer['tick'])
        self.assertIn('nbt={OnGround:1b}',offer['eligible'])
        self.assertIn('owpa_home=3',offer['eligible'])
        self.assertIn('/trigger owcb_order set 2',offer['offer/hint'])
        self.assertIn('/trigger owcb_order set 1',offer['offer'])
        guard='execute unless function '+NS+':offer/check run return 0'
        self.assertEqual(offer['offer'].splitlines()[0],guard)
        self.assertEqual(offer['order'].splitlines()[0],guard)
        check=offer['offer/check']
        for key in ('issued','tool','stock','capacity'):
            denial='offer/refuse/'+key
            self.assertIn('run return run function '+NS+':'+denial,check)
            self.assertTrue(offer[denial].endswith('return 0\n'))
        self.assertEqual(check.count(' run clear @s'),3)
        for line in check.splitlines():
            if ' run clear @s' in line:self.assertTrue(line.endswith(' 0'))
        self.assertNotRegex(check, r'item (modify|replace)|tag @s add|:place/')
        self.assertEqual(check.count('unless items entity @s hotbar.'),9)
        self.assertEqual(check.count('unless items entity @s inventory.'),27)
        self.assertEqual(offer['order'].count('owcb_paid run clear'),3)
if __name__=='__main__':unittest.main()
