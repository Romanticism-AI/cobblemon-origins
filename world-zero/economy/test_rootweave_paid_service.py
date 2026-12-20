from collections import defaultdict
import os
from pathlib import Path
import re
import unittest

import rootweave_paid_service as m


class Commands:
    """Run emitted guard and repair functions with bounded native inventory facts."""
    def __init__(self,files,grade=1,wear=0):
        self.f=files;self.s=defaultdict(int);self.qty=1;self.grade=grade;self.owner=17
        self.current=True;self.right_tool=True;self.correct_nbt=True;self.live=True;self.did_commit=True
        self.s.update({m.INPUT:grade+1,m.WEAR:wear,m.NOW:100,m.SEEN:100,m.SESSION:1,
                       'owhb_logout':1,'owhb_rank':2,'owhb_owner':17,'owrh_id':17,m.G:1})
        self.storage=None;self.cost=0

    def check(self,expr):
        if expr.startswith('function '):
            path=expr.split(':')[-1]
            if path=='access' and expr.startswith(f'function {m.QUALIFY}:'):return self.current
            return self.run(path)==1
        if expr.startswith('entity '):return not self.live
        if expr.startswith('items entity @s '):
            if 'weapon.mainhand' in expr:
                return self.right_tool and self.correct_nbt and m.item(str(self.owner)) in expr
            return bool(self.qty and f'quality:{self.grade}' in expr)
        p=re.fullmatch(r'score \S+ (\w+) (matches (-?\d*)(\.\.)?(-?\d*)|= @s (\w+))',expr)
        if not p:raise AssertionError(expr)
        a,_,lo,interval,hi,b=p.groups();value=self.s[a]
        if b:return value==self.s[b]
        if not interval:return value==int(lo+hi)
        return (not lo or value>=int(lo)) and (not hi or value<=int(hi))

    def command(self,line):
        macro=line.startswith('$')
        if macro:line=line[1:].replace('$(owner)',str(self.storage))
        if line.startswith('execute '):
            cond,line=line[8:].split(' run ',1)
            if cond.startswith('if ') or cond.startswith('unless '):
                mode,cond=cond.split(' ',1)
                if self.check(cond)!=(mode=='if'):return None
            elif cond.startswith('store result storage ') and line=='scoreboard players get @s owrh_id':
                self.storage=self.s['owrh_id'];return None
            elif cond.startswith('store result score @s ') and '/ticket with storage' in line:
                key=cond.split()[-1];self.s[key]=self.run('held/ticket') or 0;return None
            elif cond.startswith('store success score @s ') and line.endswith(':consume_one'):
                yes=self.did_commit and self.qty>0
                if yes:self.qty-=1;self.cost+=1
                self.s[cond.split()[-1]]=int(yes);return None
            else:raise AssertionError(cond)
            return self.command(line)
        if line.startswith('scoreboard players '):
            t=line.split();k=t[4]
            if t[2]=='set':self.s[k]=int(t[-1])
            elif t[2]=='add':self.s[k]+=int(t[-1])
            elif t[2]=='operation':
                val=self.s[t[-1]]
                self.s[k]=self.s[k]-val if t[5]=='-=' else val
            else:raise AssertionError(line)
            return None
        if line.startswith('data remove storage '):self.storage=None;return None
        if line.startswith('return run scoreboard players get'):return self.s[line.split()[-1]]
        if line=='return 1':return 1
        if line=='return 0' or line.startswith('return run tellraw '):return 0
        if line.startswith('tellraw '):return None
        raise AssertionError(line)

    def run(self,k):
        for line in self.f[m.P+k+'.mcfunction'].decode().splitlines():
            answer=self.command(line)
            if answer is not None:return answer
        return 0


@unittest.skipUnless(os.getenv('ORIGINS_ROOTWEAVE_EXACT_PACKS'),'exact OFF qualification/Rootweave Bank packs required')
class Service(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_ROOTWEAVE_EXACT_PACKS'])
        cls.raw=((p/'ORIGINS-Stormlee-Qualification-OFF.zip').read_bytes(),(p/'ORIGINS-Stormfern-Rootweave-OFF.zip').read_bytes())
        cls.body=m.build(*cls.raw)
        cls.f=m.read(cls.body,'f0b6be91ecce136f37f7f70ce6fcfdd139e4356e4b6a68bd764b257ebbcbc732')

    def test_no_shared_pack_mutations_and_exact_positive_wear_guard_retained(self):
        a=m.read(self.raw[0],m.QUAL);b=m.read(self.raw[1],m.FERN_PACK)
        self.assertEqual(set(self.f)&(set(a)|set(b)),{'pack.mcmeta','data/minecraft/tags/function/load.json',
                                                   'data/minecraft/tags/function/tick.json'})
        self.assertIn(b'uses2 matches 1..12',a[f'data/{m.QUALIFY}/function/held_tier2.mcfunction'])
        self.assertIn(b'uses2 matches 0..12',self.f[m.P+'access.mcfunction'])
        self.assertEqual(self.body,m.build(*self.raw))
        self.assertIn(m.item().encode(),self.f[m.P+'held/ticket.mcfunction'])
        with self.assertRaises(ValueError):m.build(self.raw[0]+b' ',self.raw[1])

    def test_empty_shared_wear_can_repair_each_exact_grade(self):
        for q,gain in enumerate(m.RESTORE,1):
            h=Commands(self.f,grade=q,wear=0)
            self.assertEqual(h.run(f'repair/{q}'),1)
            self.assertEqual((h.qty,h.cost,h.s[m.WEAR]),(0,1,gain))
            self.assertEqual(h.run(f'repair/{q}'),0)
            self.assertLessEqual(h.s[m.WEAR],12)
            self.assertEqual(h.storage,None)

    def test_full_doses_keep_wear_cap_and_recovery_exhaustion_boundary(self):
        for q,gain in enumerate(m.RESTORE,1):
            near=Commands(self.f,grade=q,wear=12-gain)
            self.assertEqual(near.run(f'repair/{q}'),1)
            self.assertEqual(near.s[m.WEAR],12)
            over=Commands(self.f,grade=q,wear=13-gain)
            self.assertEqual(over.run(f'repair/{q}'),0)
            self.assertEqual((over.qty,over.cost,over.s[m.WEAR]),(1,0,13-gain))

    def test_wrong_owner_or_scope_never_consumes(self):
        for trial in ('foreign','legacy','spoof','missing','rejoin','old_request','wrong_grade','wrong_court','dead','rank','owner','failed_consume'):
            h=Commands(self.f)
            if trial=='foreign':h.owner=33
            if trial=='legacy':h.right_tool=False
            if trial=='spoof':h.correct_nbt=False
            if trial=='missing':h.qty=0
            if trial=='rejoin':h.s['owhb_logout']=2
            if trial=='old_request':h.s[m.SEEN]=98
            if trial=='wrong_grade':h.grade=2
            if trial=='wrong_court':h.current=False
            if trial=='dead':h.live=False
            if trial=='rank':h.s['owhb_rank']=1
            if trial=='owner':h.s['owhb_owner']=33
            if trial=='failed_consume':h.did_commit=False
            with self.subTest(trial=trial):
                self.assertEqual(h.run('repair/1'),0)
                self.assertEqual((h.cost,h.s[m.WEAR]),(0,0))


if __name__=='__main__':unittest.main()
