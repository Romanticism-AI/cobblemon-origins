from dataclasses import replace
from pathlib import Path
import os
import unittest
from uuid import UUID
import private_barter as b

def uid(n):return UUID(int=n)
def make(n,realm,qty,good,tool,extra=None):
    slots=(b.Cell(good,qty),b.Cell(tool,1),extra)+(None,)*33
    return b.Player(uid(n),realm,5,b.STANDS[n-1],slots,3,True,True,True,True,True)

@unittest.skipUnless(os.environ.get('ORIGINS_ARCHIVE_JOB'),'exact archive geometry needed')
class Barter(unittest.TestCase):
    def setUp(self):
        self.args=dict(session=uid(4),nonce=uid(3),tick=100,archive_job=Path(os.environ['ORIGINS_ARCHIVE_JOB']))
        self.a=make(1,1,3,b.timber(1),b.AXE)
        self.m=make(2,3,4,b.copper(1),b.PICK)
        self.c=(b.Consent(uid(1),uid(2),uid(4),uid(3),60),b.Consent(uid(2),uid(1),uid(4),uid(3),100))
    def quote(self,a=None,m=None,c=None,**kw):
        return b.evaluate((a or self.a,m or self.m),c or self.c,**(self.args|kw))
    def test_exact_and_no_mutation(self):
        expected=self.quote();self.assertEqual(self.quote(),expected)
        self.assertFalse(expected['settlement_authorized']);self.assertEqual(expected['live_server_writes'],0)
        self.assertEqual([x['retained_repair_stock'] for x in expected['plan']],[2,3])
        self.assertEqual([x['receive']['slot'] for x in expected['plan']],[2,2])
        self.assertEqual([x['offer']['before']['count']-x['offer']['after']['count'] for x in expected['plan']],[1,1])
        self.assertEqual([x['receive']['after']['item']['model'] for x in expected['plan']],[423233,423211])
        self.assertEqual([x['issuer'] for x in expected['plan']],[[1,5],[3,5]])
    def test_stock_and_upper_grades_exhaustive(self):
        for side,min_n in ((1,3),(3,4)):
            factory,tool=(b.timber,b.AXE) if side==1 else (b.copper,b.PICK)
            for q in (1,2,3):
                for n in range(1,8):
                    for extra in (None,b.Cell(factory(2),1),b.Cell(b.Stock(factory(1).base,factory(1).model,'fake'),1)):
                        with self.subTest(side=side,q=q,n=n,extra=extra):
                            p=make(1 if side==1 else 2,side,n,factory(q),tool,extra)
                            kw={'a' if side==1 else 'm':p}
                            allowed=q==1 and n+int(extra==b.Cell(factory(2),1))>=min_n
                            if allowed:self.assertFalse(self.quote(**kw)['settlement_authorized'])
                            else:
                                with self.assertRaises(b.Refused):self.quote(**kw)
    def test_refuse_missing_capacity_bad_identity_and_scope(self):
        fill=b.Cell(b.Stock('minecraft:cobblestone',0,'{}'),64)
        cases=[replace(self.a,inventory=self.a.inventory[:2]+(fill,)*34),
               replace(self.a,uuid=self.m.uuid),replace(self.a,issuer_id=0),
               replace(self.a,feet=self.m.feet),replace(self.a,wear=2),replace(self.a,wear=True),
               replace(self.a,inventory=(self.a.inventory[0],fill)+self.a.inventory[2:])]
        cases.extend(replace(self.a,**{k:False}) for k in ('adventure','alive','overworld','issued','paid_service'))
        for a in cases:
            with self.assertRaises(b.Refused):self.quote(a=a)
        with self.assertRaises(b.Refused):self.quote(used={(uid(4),uid(3))})
        for invalid in (replace(self.c[0],tick=59),replace(self.c[0],tick=101),replace(self.c[0],partner=uid(1)),
                        replace(self.c[0],actor=uid(2)),replace(self.c[0],nonce=uid(6)),replace(self.c[0],session=uid(6))):
            with self.assertRaises(b.Refused):self.quote(c=(invalid,self.c[1]))

if __name__=='__main__':unittest.main()
