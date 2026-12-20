"""Exercise exact emitted order/placement/award statements with a reference interpreter."""
import json
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'economy'))
from test_workshop_paid_delivery import Case

import shore_cook_paid_delivery as d

PITH=(-1,1)
CAKE=(423245,1)


class CookCase(Case):
    def __init__(self,pack):
        super().__init__({k:v.decode() for k,v in pack.items()})
        self.partial=False
        self.set('#armed','owca_gate',1)
        self.set('#armed','owpa_gate',1)
        for p in ('alice','bob'):
            self.set(p,'owxsh_order',1)

    @staticmethod
    def stock(text):
        return PITH if 'origins_seed' in text else Case.stock(text)

    def proc(self,path):
        if path=='cook/eligible':
            # Same immutable production eligibility is compared separately.
            return 1
        for line in self.files[d.P+path+'.mcfunction'].splitlines():
            v=self.cmd(line)
            if v is not None:
                return v
        return 0

    def cmd(self,c,record=False):
        if self.partial and c.startswith('clear @s ') and c.endswith(' 2'):
            c=c[:-1]+'1'
        return super().cmd(c,record)


class PaidCook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shore=os.getenv('ORIGINS_EXACT_SCOPED_COOK')
        peer=os.getenv('ORIGINS_EXACT_PAID_WORKSHOP')
        if not shore or not peer:
            raise unittest.SkipTest('exact integrated Cook + paid Workshop input required')
        cls.raw=Path(shore).read_bytes()
        cls.peer=Path(peer).read_bytes()
        cls.old=d.cook.read(cls.raw)
        cls.new=d.build(cls.raw,cls.peer)

    @staticmethod
    def actor(f,p='alice',qty=4):
        f.fill(p,[('hotbar.0',PITH,qty)])

    def test_old_failure_prefix_and_new_payment_first(self):
        for pack,count in ((self.old,1),(self.new,0)):
            f=CookCase(pack)
            self.actor(f)
            f.stop_before_cost=True
            with self.assertRaises(InterruptedError):
                f.run('alice','cook/order')
            self.assertEqual(len(f.outputs),count)
            self.assertIsNone(f.get('alice','owxsh_pract'))
            self.assertIsNone(f.get('alice',d.cook.XP))

    def test_partial_or_zero_debit_never_runs_output_or_award(self):
        for partial in (False,True):
            f=CookCase(self.new)
            self.actor(f)
            f.partial=partial
            f.refused_model=None if partial else PITH[0]
            f.run('alice','cook/order')
            self.assertEqual(f.outputs,[])
            self.assertIsNone(f.get('alice','owxsh_pract'))
            self.assertIsNone(f.get('alice',d.cook.XP))
            f.run('alice','cook/place/2')
            f.run('alice','cook/profession/award')
            self.assertEqual(f.outputs,[])
            self.assertIsNone(f.get('alice',d.cook.XP))

    def test_repeat_and_two_actors_cannot_reuse_receipt_or_xp(self):
        f=CookCase(self.new)
        for p in ('alice','bob'):
            self.actor(f,p)
        for p in ('alice','bob','alice','bob','bob','alice'):
            f.run(p,'cook/order')
            f.run(p,'cook/profession/award')
            for i in (1,2,3):
                f.run(p,f'cook/place/{i}')
        for p in ('alice','bob'):
            self.assertEqual(f.get(p,d.cook.XP),24)
            self.assertEqual(f.get(p,'owxsh_pract'),2)
            self.assertEqual(f.get(p,d.MARK),None)
            self.assertEqual(f.get(p,d.cook.REQ),None)
            self.assertEqual(sorted(f.inventory[p].values()),[(CAKE,1),(CAKE,1)])
        self.assertEqual([x[0] for x in f.outputs],['alice','bob','alice','bob'])
        for i,(p,k,receipts) in enumerate(f.outputs,1):
            self.assertEqual(receipts[-1],(p,PITH,2))
            self.assertEqual(len(receipts),i)

    def test_capacity_and_failed_placement(self):
        f=CookCase(self.new)
        f.fill('alice',[(i,PITH,4) for i in d.S])
        f.run('alice','cook/order')
        self.assertEqual((f.receipts,f.outputs),([],[]))
        self.assertIsNone(f.get('alice',d.cook.XP))
        self.actor(f)
        f.block_payout=True
        f.run('alice','cook/order')
        self.assertEqual(f.receipts,[('alice',PITH,2)])
        self.assertEqual(f.outputs,[])
        self.assertIsNone(f.get('alice',d.cook.XP))
        self.assertIsNone(f.get('alice','owxsh_pract'))

    def test_exact_peer_off_scope_and_no_namespace_ownership_overlap(self):
        for row in ((self.raw+b'0',self.peer),(self.raw,self.peer+b'0')):
            with self.assertRaises(ValueError):
                d.build(*row)
        with self.assertRaises(ValueError):
            d.build(self.raw,self.raw)
        p=d.cook.read(self.peer)
        shared={name for name in p.keys() & self.new.keys() if name.startswith('data/')}
        self.assertEqual(shared,{'data/minecraft/tags/function/'+k+'.json' for k in ('tick','load')})
        for n in shared:
            a,b=json.loads(p[n]),json.loads(self.new[n])
            self.assertFalse(a.get('replace') or b.get('replace'))
            self.assertTrue(set(a['values']).isdisjoint(b['values']))
        for f in ('cook/eligible','cook/profession/award','cook/profession/derive'):
            n=d.P+f+'.mcfunction'
            self.assertEqual(self.new[n],self.old[n])
        meta=json.loads(self.new[d.XP_META])
        self.assertEqual(meta['workshopCraftXpSha256'],d.WORKSHOP)
        self.assertFalse(meta['active'])


if __name__=='__main__':
    unittest.main()
