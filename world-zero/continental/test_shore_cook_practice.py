from io import BytesIO
import os
from pathlib import Path
import unittest
from zipfile import ZipFile
from shore_cook_practice import replace,PREFIX,COUNTER


def bundle(raw):
    with ZipFile(BytesIO(raw)) as z:return {k:z.read(k) for k in z.namelist()}


def outcome_order(script, *, eligible=True, request=True, stock=2, inserted=True, paid=2, practice=0):
    # Interpret the actual ordered failure gates and counters of the emitted
    # transaction. Minecraft selectors/protocol remain separate native checks.
    inventory=stock
    cakes=0
    for line in script.splitlines():
        if ':cook/eligible' in line and not eligible:return inventory,cakes,practice
        if 'owxsh_order matches 1' in line and not request:return inventory,cakes,practice
        if 'owxsh_count matches 2..' in line and stock<2:return inventory,cakes,practice
        if 'owxsh_slot matches 1..36' in line:
            if not inserted:return inventory,cakes,practice
            cakes=1
        if line.startswith('execute store result score @s owxsh_paid run clear'):
            inventory-=paid
        if 'owxsh_paid matches 2' in line and paid!=2:return stock,0,practice
        if line.startswith(f'execute if score @s {COUNTER} matches 0..2'):
            if practice<3:practice+=1
    return inventory,cakes,practice


@unittest.skipUnless(os.environ.get("ORIGINS_SHORE_COOK_PACK"),"exact scoped Shore Cook package required")
class CookPractice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(os.environ['ORIGINS_SHORE_COOK_PACK']).read_bytes()
        cls.new=replace(cls.raw)
        cls.files=bundle(cls.new)
        cls.order=cls.files[PREFIX+'cook/order.mcfunction'].decode()

    def test_exact_pack_and_unchanged_provider(self):
        self.assertEqual(self.new,replace(self.raw))
        with self.assertRaises(ValueError):replace(self.raw[:-1])
        old=bundle(self.raw)
        self.assertEqual({k.removeprefix(PREFIX) for k in old if old[k]!=self.files[k]},
                         {'load.mcfunction','cook/order.mcfunction','cook/desk.mcfunction'})
        load=self.files[PREFIX+'load.mcfunction'].decode()
        self.assertIn(f'objectives add {COUNTER} dummy',load)
        self.assertNotIn(f'players reset * {COUNTER}',load)
        self.assertIn('set #armed owxsh_cook 0',load)

    def test_successive_different_paid_batches_without_minting_progression(self):
        completed=0
        for _ in range(4):
            inventory,cakes,completed=outcome_order(self.order,stock=2,practice=completed)
            self.assertEqual((inventory,cakes),(0,1))
        self.assertEqual(completed,3)
        for key,value in self.files.items():
            if key.endswith('.mcfunction'):
                self.assertNotIn('experience add',value.decode())

    def test_every_rejection_preserves_ledger_and_stock(self):
        for inputs,stock in [({'eligible':False},2),({'request':False},2),({'stock':1},1),
                             ({'inserted':False},2),({'paid':1},2),({'paid':0},2)]:
            self.assertEqual(outcome_order(self.order,practice=1,**inputs),(stock,0,1))
        self.assertEqual(outcome_order(self.order,stock=0,practice=1),(0,0,1))

if __name__=='__main__':unittest.main()
