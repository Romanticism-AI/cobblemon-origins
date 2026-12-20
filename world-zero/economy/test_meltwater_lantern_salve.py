from collections import defaultdict
from pathlib import Path
import os
import re
import unittest

import meltwater_lantern_salve as m


class Commands:
    """Read actual generated functions in a bounded inventory/score fixture."""
    def __init__(self,files):
        self.f=files;self.s=defaultdict(int)
        self.bag={'pith':4,'q1':2,'q2':1,'q3':1,'salve':0}
        self.s.update({m.G:1,m.XP_GATE:1,m.CONTEXT:1,m.INPUT:1,m.SEEN:42,m.NOW:42,m.LEAVE:1,'owrp_leaves':1})
        self.bench=True;self.bank=False;self.place=True;self.capacity=True;self.active=False
        self.fail=None;self.repair_replay=False;self.effects=[]

    def guard(self,text):
        if text.startswith('function '):
            if text.endswith('eligible/bench'):return self.bench
            if text.endswith('eligible/bank'):return self.bank
            if text.endswith(':fresh'):
                return self.s[m.LEAVE]==self.s['owrp_leaves'] and 0<=self.s[m.NOW]-self.s[m.SEEN]<=1
            raise AssertionError(text)
        if text.startswith('items entity @s weapon.offhand'):return self.bag['salve']>0
        if text.startswith('items entity @s '):return not self.capacity
        if text.startswith('data entity @s '):return self.active
        match=re.fullmatch(r'score \S+ (\w+) matches (-?\d*)(\.\.)?(-?\d*)',text)
        if not match:raise AssertionError(text)
        key,a,interval,b=match.groups();current=self.s[key]
        if not interval:return current==int(a+b)
        return (not a or current>=int(a)) and (not b or current<=int(b))

    def command(self,x):
        if x.startswith('execute '):
            cond,x=x[8:].split(' run ',1)
            while cond.startswith(('if ','unless ')):
                mode,cond=cond.split(' ',1)
                end=re.search(' (?:if |unless |store )',cond)
                pred=cond[:end.start()] if end else cond
                cond=cond[end.start()+1:] if end else ''
                if self.guard(pred)!=(mode=='if'):return False
            if cond:
                action=cond.split();assert action[:2] in (['store','result'],['store','success']),cond
                obj=action[4]
                if x.startswith('clear '):
                    key='pith' if 'river_pith' in x else 'q'+re.search(r'quality:(\d)',x)[1]
                    cost=int(x.rsplit(' ',1)[1])
                    if cost:
                        n=min(cost,self.bag[key]) if key!=self.fail else 0
                        self.bag[key]-=n;self.effects.append((key,n))
                    else:n=self.bag[key]
                elif x.startswith('item replace '):
                    n=int(self.place);self.bag['salve']+=n;self.effects.append(('delivery',n))
                elif x.startswith('item modify '):
                    n=min(1,self.bag['salve']);self.bag['salve']-=n;self.effects.append(('use',n))
                else:raise AssertionError(x)
                self.s[obj]=n;return False
            return self.command(x)
        if x.startswith('scoreboard players '):
            parts=x.split();op=parts[2];obj=parts[4]
            if op=='set':self.s[obj]=int(parts[-1])
            elif op=='add':self.s[obj]+=int(parts[-1])
            elif op=='operation':self.s[obj]+=self.s[parts[-1]]
            else:raise AssertionError(x)
            return False
        if x.startswith(f'function {m.NS}:'):
            self.run(x.rsplit(':',1)[1]);return False
        if x=='return run function origins_professions:craft_profession/commit/alch':
            self.s['owcpx_alch_xp']=min(m.CURVE[-1],self.s['owcpx_alch_xp']+self.s[m.GAIN])
            self.effects.append(('xp',));return True
        if x.startswith('effect give '):
            self.effects.append(('night_vision',int(x.split()[4])));return False
        if x.startswith('return '):return True
        if x.startswith('tellraw '):return False
        raise AssertionError(x)

    def run(self,key):
        for line in self.f[m.P+key+'.mcfunction'].decode().splitlines():
            if self.command(line):break


@unittest.skipUnless(os.getenv('ORIGINS_LANTERN_SALVE_PACKS'),'exact V5 inputs required')
class Salve(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_LANTERN_SALVE_PACKS'])
        cls.raw=tuple((p/n).read_bytes() for n in ('ORIGINS-Canonical-Workshops-OFF.zip',
          'Shore-Field-Cook-Scoped-XP-OFF.zip','ORIGINS-Canonical-Frostpine-OFF.zip'))
        cls.body=m.build(*cls.raw)
        cls.f=m.read(cls.body,'700f1d386ef8d321af3bd47e338f860db018c92bbbb04a489e7144804cb51ae3')

    def test_deterministic_addon_and_no_original_file_collision_except_aggregated_tags(self):
        self.assertEqual(self.body,m.build(*self.raw))
        all_existing=set().union(*(m.read(b,pin).keys() for b,pin in zip(self.raw,(m.WORKSHOP,m.SHORE,m.FROSTPINE))))
        self.assertEqual(set(self.f)&all_existing,{'pack.mcmeta','data/minecraft/tags/function/load.json','data/minecraft/tags/function/tick.json'})
        self.assertIn(b'scoreboard players set #armed owml_gate 0',self.f[m.P+'load.mcfunction'])
        with self.assertRaisesRegex(ValueError,'exact OFF'):m.build(self.raw[0]+b' ',*self.raw[1:])

    def test_paid_repeat_and_burned_placement_receipt(self):
        h=Commands(self.f);h.run('craft')
        self.assertEqual(h.effects,[('pith',1),('q1',1),('delivery',1),('xp',)])
        self.assertEqual((h.bag['salve'],h.s['owcpx_alch_xp'],h.s[m.PRACTICE]),(1,12,1))
        h.run('deliver');h.run('paid')
        self.assertEqual((h.bag['salve'],h.s['owcpx_alch_xp']),(1,12))
        h.s[m.INPUT]=1;h.run('craft')
        self.assertEqual((h.bag['pith'],h.bag['q1']+h.bag['q2']+h.bag['q3']),(2,2))
        self.assertEqual((h.bag['salve'],h.s['owcpx_alch_xp'],h.s[m.PRACTICE]),(2,18,2))
        h.s[m.INPUT]=1;h.run('craft')
        self.assertEqual(h.bag['pith'],2);self.assertEqual(h.bag['salve'],2)

    def test_no_cook_or_repair_starvation_and_real_delivery_witness(self):
        for bad in ('pith','timber','capacity','wrong_bench','partial','placement'):
            h=Commands(self.f)
            if bad=='pith':h.bag['pith']=2
            if bad=='timber':h.bag.update(q1=1,q2=1,q3=0)
            if bad=='capacity':h.capacity=False
            if bad=='wrong_bench':h.bench=False
            if bad=='partial':h.fail='q1'
            if bad=='placement':h.place=False
            h.run('craft');h.run('paid')
            with self.subTest(bad=bad):
                self.assertEqual((h.bag['salve'],h.s['owcpx_alch_xp'],h.s[m.PRACTICE]),(0,0,0))
                self.assertGreaterEqual(h.bag['pith'],2)
                self.assertGreaterEqual(h.bag['q1']+h.bag['q2']+h.bag['q3'],2)

    def test_consumes_only_at_fresh_bank_and_without_cooldown_or_active_buff(self):
        for bad in ('none','wrong_bank','cooldown','existing','rejoined','stale','copied_bench_click'):
            h=Commands(self.f);h.bag['salve']=1;h.bank=True;h.s[m.CONTEXT]=2;h.s[m.INPUT]=2
            if bad=='wrong_bank':h.bank=False
            if bad=='cooldown':h.s[m.CD]=2
            if bad=='existing':h.active=True
            if bad=='rejoined':h.s['owrp_leaves']=2
            if bad=='stale':h.s[m.SEEN]=40
            if bad=='copied_bench_click':h.s[m.CONTEXT]=1
            h.run('apply')
            with self.subTest(bad=bad):
                self.assertEqual(h.bag['salve'],0 if bad=='none' else 1)
                self.assertEqual(h.effects,[('use',1),('night_vision',18)] if bad=='none' else [])
                self.assertEqual(h.s['owcpx_alch_xp'],0)
            if bad=='none':
                self.assertEqual(h.s[m.CD],1200)
                h.bag['salve']=1;h.s[m.INPUT]=2;h.run('apply');self.assertEqual(h.bag['salve'],1)


if __name__=='__main__':unittest.main()
