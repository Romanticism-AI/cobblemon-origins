"""Exact emitted Q2 price, reserves, fresh settlement and paid-slot boundary tests."""
import json
import os
from pathlib import Path
import re
import unittest

import meltwater_lantern_salve_q2 as q
m=q.m


class Craft:
    def __init__(self,pack,pith,timber,graduates=2,room=True,fresh=True,bench=True):
        self.pack=pack
        self.stock={m.STOCK:pith,**{m.TIMBER[n]:timber[n-1] for n in (1,2,3)}}
        self.score={m.INPUT:3,m.CONTEXT:1,q.LEDGER:graduates}
        self.room=room;self.fresh=fresh;self.bench=bench
        self.result=0;self.paid_calls=0

    def scores(self,subject,match):
        val=self.score.get(subject)
        if val is None:return False
        if '..' not in match:return val==int(match)
        lo,hi=match.split('..',1)
        return (not lo or val>=int(lo)) and (not hi or val<=int(hi))

    def run(self):
        for row in self.pack[m.P+'q2/craft.mcfunction'].decode().splitlines():
            if row.startswith('execute unless function '):
                f=row.split(' run ',1)[0].rsplit(':',1)[1]
                if not {'eligible/bench':self.bench,'fresh':self.fresh}[f]:return
            elif row.startswith('execute unless score '):
                k,r=re.search(r'@s (\S+) matches (\S+)',row).groups()
                if not self.scores(k,r):return
            elif row.startswith('scoreboard players set '):
                a=row.split();self.score[a[4]]=int(a[5])
            elif row.startswith('scoreboard players operation '):
                a=row.split();key,op,src=a[4],a[5],a[7]
                self.score[key]=(self.score[key] if op=='+=' else 0)+self.score[src]
            elif row.startswith('execute store result score '):
                k,operand,n=re.fullmatch(r'execute store result score @s (\S+) run clear @s (.*) (\d+)',row).groups()
                n=int(n)
                found=min(self.stock[operand],n) if n else self.stock[operand]
                if n:self.stock[operand]-=found
                self.score[k]=found
            elif row.startswith('execute if score '):
                # Existing complete 36-slot traversal, only flag one slot.
                assert 'unless items entity @s ' in row
                if self.room and self.score[m.SLOT]==0:
                    self.score[m.SLOT]=int(row.rsplit(' ',1)[1])
            elif row=='function '+m.NS+':q2/deliver':
                assert self.score[m.PAID]==1 and self.score[m.SLOT] in range(1,37)
                assert self.pack[m.P+'q2/deliver.mcfunction'].decode().count('quality:2')==36
                self.score[m.PAID]=0;self.score[m.OK]=1;self.result+=1
            elif row=='function '+m.NS+':q2/paid':
                assert self.result==1;self.paid_calls+=1
            elif row.startswith('tellraw '):pass
            else:raise AssertionError(row)


@unittest.skipUnless(os.getenv('ORIGINS_SALVE_Q2_PREDECESSOR') and os.getenv('ORIGINS_ECONOMY_Q2_INPUT'),'exact prior Salve and full integrated economy required')
class Salve(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=Path(os.environ['ORIGINS_SALVE_Q2_PREDECESSOR']).read_bytes()
        cls.b=Path(os.environ['ORIGINS_ECONOMY_Q2_INPUT']).read_bytes()
        result=q.build(cls.a,cls.b)
        cls.out=q.read(result,q.sha(result))
        cls.old=q.read(cls.a,q.SOURCE)

    def test_paid_q2_preserves_both_reserves_and_uses_actual_grade(self):
        cases=[((4,(1,1,1)),True),((3,(1,1,1)),False),((5,(1,0,2)),False),
               ((4,(0,1,1)),False),((10,(0,2,1)),True)]
        for (pith,timber),ok in cases:
            craft=Craft(self.out,pith,timber);before=craft.stock.copy();craft.run()
            want=before.copy()
            if ok:want[m.STOCK]-=2;want[m.TIMBER[2]]-=1
            self.assertEqual(want,craft.stock,(pith,timber))
            self.assertEqual((craft.result,craft.paid_calls),(int(ok),int(ok)))

    def test_no_provisional_issue_wrong_room_or_unearned_order(self):
        for negative in ({'graduates':1},{'room':False},{'fresh':False},{'bench':False}):
            o=Craft(self.out,4,(2,1,1),**negative);before=o.stock.copy()
            o.run()
            self.assertEqual(before,o.stock)
            self.assertEqual((o.result,o.paid_calls),(0,0))

    def test_q1_preserves_original_recipe_and_q2_evidence_boundaries(self):
        for path in ('craft','deliver','apply','eligible/bench','eligible/bank','fresh'):
            key=m.P+path+'.mcfunction'
            self.assertEqual(self.out[key],self.old[key])
        paid=self.out[m.P+'paid.mcfunction'].decode().splitlines()
        rank=next(i for i,line in enumerate(paid) if f'add @s {q.LEDGER} 1' in line)
        self.assertGreater(rank,next(i for i,line in enumerate(paid) if ':eligible/bench' in line))
        q2=self.out[m.P+'q2/paid.mcfunction'].decode()
        self.assertNotIn(q.LEDGER,q2)
        self.assertIn('owcpx_gain 9',q2)
        self.assertNotIn('add @s owcpx_gain',q2)
        apply=self.out[m.P+'q2/apply.mcfunction'].decode()
        self.assertIn('minecraft:night_vision 28 0',apply)
        self.assertIn('owml_cd 1200',apply)
        self.assertIn('quality:2',apply)
        self.assertLess(apply.index(':consume_one'),apply.index('run return 0',apply.index(':consume_one')))
        self.assertLess(apply.index(':consume_one'),apply.index('effect give'))
        with self.assertRaises(ValueError):q.build(self.a+b' ',self.b)
        with self.assertRaises(ValueError):q.build(self.a,self.b+b' ')
        peer=json.loads(self.out[q.PROOF])
        expected=json.loads(q.read(self.b,q.INTEGRATED)['Compatibility-Proof.json'])['members']
        self.assertEqual(peer['shoreSha256'],expected[q.NAMES['cook']])
        self.assertEqual(peer['workshopSha256'],expected[q.NAMES['workshop']])


if __name__=='__main__':unittest.main()
