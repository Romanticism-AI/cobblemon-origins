from io import BytesIO
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from test_workshop_paid_delivery import Case
import zapdos_blacksmith_foundation as z

CLAY=(423250,1)
FIBER=(423231,1)
MOLD=(0,1)


class FoundationCase(Case):
    @staticmethod
    def stock(text):
        if 'origins_training' in text:return MOLD
        return Case.stock(text)

    def order(self,owner):
        self.set(owner,z.PRACTICE,self.get(owner,z.PRACTICE) or 0)
        self.set(owner,'owrp_input',z.CODE)
        self.run(owner,z.SOURCE)

    def activate(self):
        self.set('#armed',z.GATE,1)
        self.set('#armed','owca_gate',1)

    def seed(self,p='alice',q=1):
        self.fill(p,[('hotbar.0',(CLAY[0],q),3),('hotbar.1',FIBER,3)])


class Foundation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paid=os.getenv('ORIGINS_EXACT_PAID_WORKSHOP')
        if not paid:raise unittest.SkipTest('exact paid workshop input required')
        cls.raw=Path(paid).read_bytes()
        cls.graph=(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes()
        cls.pack=z.build(cls.raw,cls.graph)

    def test_original_bootstrap_missing_and_training_uses_signed_court(self):
        with ZipFile(BytesIO(self.raw)) as ar:
            old={k:ar.read(k).decode() for k in ar.namelist()}
        self.assertFalse(any('scoreboard players add @s owrp_2_black 1' in v for v in old.values()))
        p=z.base.P
        recipe=self.pack[p+z.SOURCE+'.mcfunction']
        for k in ('court/zapdos','request/fresh','tick'):
            self.assertEqual(old[p+k+'.mcfunction'],self.pack[p+k+'.mcfunction'])
        player=self.pack[p+'player/zapdos.mcfunction']
        self.assertLess(player.index('request/fresh'),player.index(z.SOURCE))
        self.assertIn('OnGround:1b',recipe)
        self.assertIn('source:"lockbank_silt_clay"',recipe)
        self.assertIn('realm:2,gather:1b,quality:1',recipe)
        self.assertNotIn('owrp_rank',recipe)
        self.assertNotIn('owcpx_',recipe)
        self.assertIn(f'#armed {z.GATE} 0',self.pack[p+'load.mcfunction'])
        m=json.loads(self.pack['origins-zapdos-blacksmith-foundation.json'])
        self.assertFalse(any(m[k] for k in ('active','requiredForLv10','outputsSellable','cashout','roleGateChanged')))
        self.assertEqual((m['gold'],m['experience'],m['maxLocalPractice']),(0,0,1))

    def test_two_actors_receive_one_paid_local_batch_each_and_cannot_repeat(self):
        c=FoundationCase(self.pack)
        c.activate()
        for p in ('alice','bob'):c.seed(p)
        for p in ('alice','bob','alice','bob'):c.order(p)
        self.assertEqual(c.receipts,[('alice',CLAY,1),('alice',FIBER,1),('bob',CLAY,1),('bob',FIBER,1)])
        self.assertEqual([v[:2] for v in c.outputs],[('alice',MOLD),('bob',MOLD)])
        for p in ('alice','bob'):
            c.run(p,z.SOURCE+'/deliver')
            self.assertEqual(c.get(p,z.PRACTICE),1)
            self.assertEqual(c.get(p,'owcpx_black_xp'),None)
        self.assertEqual(len(c.outputs),2)

    def test_off_wrong_grade_and_failed_debit_no_credit(self):
        for stage in ('off','wrong grade','failed debit','failed output'):
            c=FoundationCase(self.pack)
            if stage!='off':c.activate()
            c.seed(q=2 if stage=='wrong grade' else 1)
            if stage=='failed debit':c.refused_model=FIBER[0]
            if stage=='failed output':c.block_payout=True
            c.order('alice')
            self.assertEqual(c.outputs,[])
            self.assertEqual(c.get('alice',z.PRACTICE),0)
            if stage in ('off','wrong grade'):self.assertEqual(c.receipts,[])


if __name__=='__main__':
    unittest.main()
