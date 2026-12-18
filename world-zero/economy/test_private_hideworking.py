import unittest
from dataclasses import replace
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from uuid import UUID
import private_hideworking as h

def u(n):return UUID(int=n)

class Hideworking(unittest.TestCase):
    def setUp(self):
        self.hide=h.Cell(h.Asset.CURED_HIDE,1,u(3))
        self.timber=h.Cell(h.Asset.FROSTPINE_TIMBER_Q1,6)
        self.account=h.Account(u(1),u(2),10,2000,(self.hide,self.timber)+(None,)*34,4,8,45,9,frozenset(),frozenset())
        self.receipt=h.PaidDrop(u(1),u(2),u(4),u(3),h.Witness.NATIVE_HOST_VICTORY_AND_PAID_DROP,h.Asset.CURED_HIDE,1,2000-h.TTL)
        self.order=h.Order(u(1),u(2),10,u(3),0,1,1999)

    def eval(self,account=None,order=None,receipt=None,now=2000):
        return h._simulate(account or self.account, order or self.order, receipt or self.receipt,now=now)

    def test_recipe_and_no_registered_factory(self):
        self.assertTrue(h.approved_recipe())
        with self.assertRaises(PermissionError):h.open_host_reducer()
        with TemporaryDirectory() as temp:
            p=Path(temp)/'wrong.json';p.write_bytes(h.BASE.read_bytes()+b'\n')
            with self.assertRaises(h.Refused):h.approved_recipe(p)

    def test_exact_one_input_output_and_separate_practice(self):
        output=self.eval()
        self.assertEqual(output,self.eval())
        a=output.account
        self.assertEqual(a.slots[:4],(None,replace(self.timber,count=5),h.Cell(h.Asset.FROSTPINE_BINDING_Q1,1),None))
        self.assertEqual((a.skinning_practice,a.class_rank,a.class_xp,a.artisan_practice),(5,8,45,9))
        self.assertEqual(a.revision,11);self.assertEqual(a.spent_paid_claims,{u(3)})
        self.assertEqual(a.spent_victories,{u(4)})
        self.assertEqual(self.account.slots[:3],(self.hide,self.timber,None))

    def test_invalid_enum_foreign_forged_or_stale(self):
        for receipt in (replace(self.receipt,witness=self.receipt.witness.value),
                        replace(self.receipt,material=h.Asset.FROSTPINE_BINDING_Q1),
                        replace(self.receipt,units=True),replace(self.receipt,units=2),
                        replace(self.receipt,claim=u(5)),replace(self.receipt,host=u(5)),
                        replace(self.receipt,session=u(5)),replace(self.receipt,victory=u(0)),
                        replace(self.receipt,tick=799),replace(self.receipt,tick=2000)):
            with self.subTest(receipt=receipt),self.assertRaises(h.Refused):self.eval(receipt=receipt)
        for o in (replace(self.order,owner=u(8)),replace(self.order,revision=True),
                  replace(self.order,revision=9),replace(self.order,hide_slot=36),
                  replace(self.order,hide_slot=True),replace(self.order,timber_slot=0)):
            with self.subTest(order=o),self.assertRaises(h.Refused):self.eval(order=o)
        with self.assertRaises(h.Refused):self.eval(now=2001)

    def test_capacity_provenance_and_replay(self):
        invalid=(self.account.slots[:2]+(self.timber,)*34,
            (replace(self.hide,paid_claim=None),self.timber)+(None,)*34,
            (replace(self.hide,count=2),self.timber)+(None,)*34,
            (self.hide,self.timber,self.hide)+(None,)*33,
            (self.hide,replace(self.timber,paid_claim=u(8)))+(None,)*34)
        for slots in invalid:
            with self.subTest(slots=slots[:4]),self.assertRaises(h.Refused):self.eval(account=replace(self.account,slots=slots))
        after=self.eval().account
        with self.assertRaisesRegex(h.Refused,'replayed'):
            self.eval(account=replace(after,slots=self.account.slots),order=replace(self.order,revision=11))
        with self.assertRaisesRegex(h.Refused,'replayed'):
            self.eval(account=replace(after,slots=(replace(self.hide,paid_claim=u(9)),)+self.account.slots[1:]),
                      order=replace(self.order,revision=11,claim=u(9)),receipt=replace(self.receipt,claim=u(9)))

    def test_partial_failure_leaves_original_unchanged(self):
        before=self.account
        with patch.object(h.json,'dumps',side_effect=OSError('synthetic receipt serialization failed')):
            with self.assertRaisesRegex(OSError,'synthetic'):self.eval()
        self.assertIs(self.account,before)
        self.assertEqual(self.account.spent_paid_claims,frozenset())
        self.assertEqual(self.account.slots[:3],(self.hide,self.timber,None))
        self.assertEqual(self.eval().account.skinning_practice,5)

if __name__=='__main__':unittest.main()
