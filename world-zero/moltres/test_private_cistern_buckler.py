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
if __name__=='__main__':unittest.main()
