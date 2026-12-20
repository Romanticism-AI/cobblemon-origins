"""Exact paid premium Cistern boundary and reproducible base economy cases."""
import json
import os
from pathlib import Path
import re
import unittest

import moltres_residual_cistern as m


class Repair:
    def __init__(self,files,wear,grade=2,held=2,count=1,eligible=True,native=True,forced_after=None,replacement=False):
        self.files=files;self.grade=grade;self.held=held;self.count=count
        self.s={m.WEAR:wear};self.eligible=eligible;self.native=native
        self.forced_after=forced_after;self.replacement=replacement

    def run(self):
        source=self.files[m.P+m.ROOT+f'/{self.grade}.mcfunction'].decode()
        self.finished=False
        # Independent exact signed scope eligibility and native slot observation;
        # evaluate the real generated command ordering and integer guards.
        for row in source.splitlines():
            if row.startswith('execute unless function '):
                assert row.split(' run ')[0].endswith('/eligible')
                if not self.eligible or self.s[m.WEAR] not in (1,2):return
            elif row.startswith('execute store result '):
                hit=re.search(r'score @s (\S+) if items entity @s weapon.offhand (.*)',row)
                self.s[hit[1]]=self.count if not self.replacement and hit[2]==m.FITTING.get(self.held) else 0
            elif row.startswith('execute store success '):
                assert row.endswith('origins_professions:consume_one')
                self.s[m.V[3]]=int(self.native)
                if self.native:
                    self.count=self.count-1 if self.forced_after is None else self.forced_after
            elif row.startswith('execute unless score '):
                # "score @s <p> matches <q>" after the two execute tokens.
                p,op,q=row.split()[4:7]
                if op=='matches':
                    lo,sep,hi=q.partition('..')
                    ok=int(lo)<=self.s[p]<=int(hi) if sep else self.s[p]==int(lo)
                else:ok=self.s[p]==self.s[row.split()[7]]
                if not ok:return
            elif row.startswith('execute if score '):
                assert row.endswith('if items entity @s weapon.offhand * run return 0')
                if self.s[m.V[1]]==0 and (self.count or self.replacement):return
            elif row.startswith('scoreboard players '):
                a=row.split();verb,key=a[2],a[4]
                if verb=='set':self.s[key]=int(a[5])
                elif verb=='remove':self.s[key]-=int(a[5])
                elif verb=='operation':self.s[key]=self.s[a[7]]
                else:raise AssertionError(row)
            elif row.startswith('tellraw @s '):
                self.finished=True
            else:raise AssertionError(row)


@unittest.skipUnless(os.getenv('ORIGINS_RESIDUAL_V8'),'exact composed V8 economy review required')
class Residual(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(os.environ['ORIGINS_RESIDUAL_V8']).read_bytes()
        cls.old=m.read(cls.raw,m.PRE)
        rebuilt=m.build(cls.raw);cls.new=m.read(rebuilt,m.c.sha(rebuilt))
        cls.ow=m.read(cls.old[m.c.REVIEW+m.c.NAMES['workshop']],m.c.sha(cls.old[m.c.REVIEW+m.c.NAMES['workshop']]))
        cls.nw=m.read(cls.new[m.c.REVIEW+m.c.NAMES['workshop']],m.c.sha(cls.new[m.c.REVIEW+m.c.NAMES['workshop']]))

    def test_predecessor_stuck_one_and_two_then_premium_paid_once(self):
        predicate=b'owrh_uses3 matches 0..0'
        for q in (2,3):
            self.assertIn(predicate,self.ow[m.P+f'use/cistern_fitting/{q}.mcfunction'])
            self.assertIn(b'owrh_uses3 matches 1..2',self.nw[m.P+f'use/cistern_fitting/{q}.mcfunction'])
            for w in (1,2):
                for count in (1,9,64):
                    s=Repair(self.nw,w,grade=q,held=q,count=count)
                    s.run()
                    self.assertEqual((s.count,s.s[m.WEAR],s.finished),(count-1,12,True))
                    s.run()
                    self.assertEqual((s.count,s.s[m.WEAR],s.finished),(count-1,12,False))

    def test_no_restore_wrong_gate_grade_paid_count_or_healthy_pick(self):
        for wear in (-2,0,3,4,12,99):
            s=Repair(self.nw,wear);s.run()
            self.assertEqual((s.count,s.s[m.WEAR],s.finished),(1,wear,False))
        for bad in ({'eligible':False},{'held':3},{'native':False},{'forced_after':1},{'replacement':True}):
            s=Repair(self.nw,2,**bad);s.run()
            self.assertEqual((s.s[m.WEAR],s.finished),(2,False))

    def test_exact_source_changed_only_scheduled_commands_and_nested_peers(self):
        touched={n for n in self.ow if self.ow[n]!=self.nw.get(n)}
        expected={m.P+'load.mcfunction',m.P+m.GUARD.split(':')[1]+'.mcfunction'}|{
            m.P+f'{name}/cistern_fitting/{q}.mcfunction' for name in ('use','field/check') for q in (2,3)}
        self.assertEqual(touched,expected)
        res=self.nw[m.P+m.GUARD.split(':')[1]+'.mcfunction']
        self.assertEqual(res.count((m.ROOT+'/eligible').encode()),2)
        for n in ('craft/cistern_fitting/1','craft/cistern_fitting/2','craft/cistern_fitting/3',
                  'use/cistern_fitting/1','regrade/cistern_fitting/2','regrade/cistern_fitting/3'):
            self.assertEqual(self.ow[m.P+n+'.mcfunction'],self.nw[m.P+n+'.mcfunction'])
        gate=self.nw[m.P+m.ROOT+'/eligible.mcfunction']
        for token in (b'OnGround:1b',b':court/moltres',b'owrh.issued3',b'owz_realm=3',b'owrh_rank=1..'):
            self.assertIn(token,gate)
        proof=json.loads(self.new['Compatibility-Proof.json'])
        self.assertTrue(proof['defaultOff'])
        self.assertEqual(proof['unchangedMembers'],20)
        self.assertEqual(m.c.manifest(self.new),proof['members'])
        with self.assertRaises(ValueError):m.build(self.raw+b' ')


if __name__=='__main__':unittest.main()
