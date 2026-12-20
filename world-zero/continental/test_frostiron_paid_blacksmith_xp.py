from collections import defaultdict
from io import BytesIO
import os
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

import frostiron_paid_blacksmith_xp as m


class Commands:
    """Read real emitted commands in a narrow offline inventory/score test harness."""
    def __init__(self,files,ore=2,available=True,debit=None,placement=True):
        self.files=files;self.score=defaultdict(int)
        self.ore=ore;self.ingot=0;self.available=available;self.forced_debit=debit;self.placement=placement
        self.score['owxfi_first']=self.score['owze_id']=17
        self.score[m.G]=self.score[m.GLOBAL_GATE]=1
        self.trace=[]

    def guard(self,cond):
        if cond.startswith('function '):return True
        if cond.startswith('items entity @s '):return not self.available
        if cond.startswith('score '):
            match=re.fullmatch(r'score (?:@s|#armed) (\w+) (matches (-?\d*)(\.\.)?(-?\d*)|= @s (\w+))',cond)
            if not match:raise AssertionError(cond)
            key,_,a,interval,b,other=match.groups()
            if other:return self.score[key]==self.score[other]
            if not interval:return self.score[key]==int(a+b)
            return (not a or self.score[key]>=int(a)) and (not b or self.score[key]<=int(b))
        raise AssertionError(cond)

    def run(self,path):
        for line in self.files[m.FUNC+path+'.mcfunction'].decode().splitlines():
            if self.command(line.lstrip('$')):break

    def command(self,x):
        if x.startswith('execute '):
            cond,x=x[8:].split(' run ',1)
            remaining=cond
            while remaining.startswith(('if ','unless ')):
                mode,remaining=remaining.split(' ',1)
                end=re.search(' (?:if |unless |store )',remaining)
                target=remaining[:end.start()] if end else remaining
                remaining=remaining[end.start()+1:] if end else ''
                if self.guard(target)!=(mode=='if'):return False
            if remaining:
                assert remaining.startswith('store result score @s '),remaining
                (field,)=remaining.split()[4:]
                assert x.startswith('clear @s '),x
                n=int(x.rsplit(' ',1)[1])
                if n==0:self.score[field]=self.ore
                else:
                    used=min(n,self.ore) if self.forced_debit is None else self.forced_debit
                    self.ore-=used;self.score[field]=used;self.trace.append('debit')
                return False
            return self.command(x)
        if x.startswith('scoreboard players set @s '):
            _,_,_,_,obj,n=x.split()
            self.score[obj]=int(n);return False
        if x.startswith('scoreboard players add @s '):
            _,_,_,_,obj,n=x.split()
            self.score[obj]+=int(n);return False
        if x.startswith(f'function {m.NS}:bench/place/'):
            slot=int(x.split(':')[1].split('/')[2].split(' ')[0])
            self.trace.append('placement')
            if self.placement:
                self.score['owxfi_placed']=1;self.score['owxfi_slot']=slot;self.ingot+=1
            return False
        if x.startswith(f'function {m.NS}:blacksmith_xp/award'):
            self.run('blacksmith_xp/award');return False
        if x=='return run function origins_professions:craft_profession/commit/black':
            self.score['owcpx_black_xp']=min(m.CURVE[-1],self.score['owcpx_black_xp']+self.score[m.GAIN])
            self.trace.append('xp');return True
        if x.startswith('return run tellraw') or x=='return 0':return True
        if x.startswith('tellraw '):return False
        raise AssertionError(x)


@unittest.skipUnless(os.getenv('ORIGINS_FROSTIRON_RECOVERY') and os.getenv('ORIGINS_FROSTIRON_WORKSHOP'),
                    'exact supervised recovery and Workshop inputs required')
class FrostironTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(os.environ['ORIGINS_FROSTIRON_RECOVERY']).read_bytes()
        cls.workshop=Path(os.environ['ORIGINS_FROSTIRON_WORKSHOP']).read_bytes()
        cls.body=m.build(cls.raw,cls.workshop)
        cls.files=m.read(cls.body,'2bfebba1f0c7c4bc6a45f33d795862168e054fa0cb743158e31f656b4fb19312')

    def test_history_recovery_scope_and_paid_order(self):
        prev=m.read(self.raw,m.RECOVERY)
        changes={k for k in prev if k in self.files and prev[k]!=self.files[k]}
        self.assertEqual(changes,{m.FUNC+'load.mcfunction',m.FUNC+'bench/smelt.mcfunction'})
        self.assertEqual(len(prev.keys()-self.files.keys()),37)
        self.assertTrue(all('/bench/undo/' in k or k.endswith('/bench/rollback.mcfunction') for k in prev.keys()-self.files.keys()))
        self.assertIn(m.FUNC+'recovery/try.mcfunction',self.files)
        self.assertEqual(self.body,m.build(self.raw,self.workshop))
        with self.assertRaisesRegex(ValueError,'exact OFF'):m.build(self.raw+b' ',self.workshop)

    def test_paid_fit_once_only_then_subsequent_real_work(self):
        f=Commands(self.files)
        f.run('bench/smelt')
        self.assertEqual((f.ore,f.ingot,f.score['owcpx_black_xp'],f.trace),(0,1,12,['debit','placement','xp']))
        f.run('blacksmith_xp/award')
        self.assertEqual(f.score['owcpx_black_xp'],12)
        f.ore=2
        f.run('bench/smelt')
        self.assertEqual((f.ingot,f.score['owcpx_black_xp']),(2,18))
        self.assertEqual(f.trace,['debit','placement','xp']*2)

    def test_failed_payment_no_slot_or_successful_placement(self):
        for controls,trace in ((dict(available=False),[]),(dict(debit=1),['debit']),
                               (dict(placement=False),['debit','placement']), (dict(ore=1),[])):
            with self.subTest(controls=controls):
                f=Commands(self.files,**controls);f.run('bench/smelt');f.run('blacksmith_xp/award')
                self.assertEqual((f.ingot,f.score['owcpx_black_xp'],f.trace),(0,0,trace))

    def test_optional_xp_gate_and_cap(self):
        f=Commands(self.files);f.score[m.G]=0
        f.run('bench/smelt')
        self.assertEqual((f.ingot,f.score['owcpx_black_xp']),(1,0))
        f.score[m.G]=1
        f.run('blacksmith_xp/award')
        self.assertEqual(f.score['owcpx_black_xp'],0)
        f.ore=2;f.score['owcpx_black_xp']=575
        f.run('bench/smelt')
        self.assertEqual(f.score['owcpx_black_xp'],576)


if __name__=="__main__":
    unittest.main()
