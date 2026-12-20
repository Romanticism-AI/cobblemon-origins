from collections import defaultdict
from pathlib import Path
import os
import re
import unittest

import lockbank_edge_shim as m


class Commands:
    """Offline tests execute emitted guard and transaction functions."""
    def __init__(self,files):
        self.files=files;self.s=defaultdict(int);self.bag={'clay':4,'fiber':2,'wrap':1,'shim':0}
        self.s.update({m.G:1,m.XP_GATE:1,m.PRACTICE:1,'owrp_input':m.CODE,m.WEAR:2,m.R:1,
                       m.SEEN:100,'owrp_seen':100,m.LEFT:1,'owrp_leaves':1,'owzs_stage':2,
                       'owca_gate':1,'owpa_gate':1,'owxt_gate':1,'owxsf_gate':1,m.FOUNDATION_GATE:1,'owrp_gate':1})
        self.slot=True;self.place=True;self.mold=True;self.tool=True
        self.location=True;self.changed_debit=None;self.effects=[];self.repair_available=True

    @staticmethod
    def kind(text):
        for hint,key in [('423250','clay'),('423231','fiber'),('423241','wrap'),('lockbank_edge_shim','shim')]:
            if hint in text:return key
        raise AssertionError(text)

    def check(self,text):
        if text.startswith('dimension '):return self.location
        if text.startswith('loaded ') or text.startswith('block '):return self.location
        if text.startswith('entity '):return 'Health:0.0f' not in text and self.location
        if text.startswith('function '):
            if text.endswith(':conservation/select_slot'):
                self.s[m.SLOT]=1 if self.slot else 0
                return self.slot
            if text.endswith('field/eligible'):return self.location and self.repair_available
            return True
        if text.startswith('items entity @s '):
            if ':consume_one' in text:raise AssertionError(text)
            if 'weapon.mainhand' in text:return self.mold if ':brick[' in text else self.tool
            if 'weapon.offhand' in text:return self.bag['shim']>0
            return not self.place
        match=re.fullmatch(r'score \S+ (\w+) (matches (-?\d*)(\.\.)?(-?\d*)|= @s (\w+))',text)
        if not match:raise AssertionError(text)
        key,_,a,interval,b,other=match.groups();current=self.s[key]
        if other:return current==self.s[other]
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
                if self.check(pred)!=(mode=='if'):return False
            if cond:
                action=cond.split()
                assert action[:2] in (['store','result'],['store','success']),cond
                obj=action[4]
                if x.startswith('clear '):
                    k=self.kind(x);cost=int(x.rsplit(' ',1)[1])
                    if cost:
                        n=min(cost,self.bag[k]) if self.changed_debit!=k else cost-1
                        self.bag[k]-=n;self.effects.append(('debit',k,n))
                    else:n=self.bag[k]
                elif x.startswith('item replace '):
                    self.bag['shim']+=1;n=1;self.effects.append(('delivery',))
                elif x.startswith('item modify ') and x.endswith(':consume_one'):
                    n=1 if self.bag['shim']>0 else 0;self.bag['shim']-=n;self.effects.append(('repair_debit',n))
                else:raise AssertionError(x)
                self.s[obj]=n;return False
            return self.command(x)
        if x.startswith('scoreboard players '):
            parts=x.split();op=parts[2];obj=parts[4]
            if op=='reset':self.s[obj]=0
            elif op=='set':self.s[obj]=int(parts[-1])
            elif op=='add':self.s[obj]+=int(parts[-1])
            elif op=='operation':
                n=self.s[parts[-1]]
                self.s[obj]=self.s[obj]-n if parts[5]=='-=' else n
            else:raise AssertionError(x)
            return False
        if x.startswith(f'function {m.N}:{m.HERE}/'):
            self.run(x.rsplit(':',1)[1]);return False
        if x=='return run function origins_professions:craft_profession/commit/black':
            self.s['owcpx_black_xp']=min(m.CURVE[-1],self.s['owcpx_black_xp']+self.s[m.GAIN]);self.effects.append(('xp',))
            return True
        if x.startswith('return '):return True
        if x.startswith('tellraw '):return False
        raise AssertionError(x)

    def run(self,key):
        if not key.startswith(m.HERE):key=m.HERE+'/'+key
        for line in self.files[m.P+key+'.mcfunction'].decode().splitlines():
            if self.command(line):break


@unittest.skipUnless(os.getenv('ORIGINS_LOCKBANK_SHIM_PACKS'),'exact V5 inputs required')
class LockbankShim(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_LOCKBANK_SHIM_PACKS'])
        cls.raw=tuple((p/n).read_bytes() for n in ('ORIGINS-Canonical-Workshops-OFF.zip',
           'ORIGINS-Lockbank-Clay-Shared-OFF.zip','ORIGINS-Canonical-Stormfern-OFF.zip'))
        cls.body=m.build(*cls.raw)
        cls.files=m.read(cls.body,m.sha256(cls.body).hexdigest())

    def test_initial_mold_and_raw_pack_are_retained(self):
        old=m.read(self.raw[0],m.WORKSHOP)
        self.assertEqual({k for k in old if old[k]!=self.files[k]},
           {m.P+n+'.mcfunction' for n in ('load','tick','player/zapdos','menu/zapdos')})
        self.assertEqual(self.body,m.build(*self.raw))
        with self.assertRaisesRegex(ValueError,'exact OFF'):m.build(self.raw[0]+b' ',*self.raw[1:])
        f=self.files[m.P+'tick.mcfunction'].decode()
        self.assertLess(f.index(m.call('field/repair')),f.index(f'reset * {m.R}'))
        self.assertLess(f.index(f'reset * {m.R}'),f.index(m.call('field/offer')))

    def test_repeat_paid_loop_and_no_xp_replay(self):
        f=Commands(self.files)
        f.run('craft')
        self.assertEqual(f.bag,{'clay':2,'fiber':1,'wrap':1,'shim':1})
        self.assertEqual((f.s[m.PRACTICE],f.s['owcpx_black_xp']),(2,16))
        self.assertEqual(f.effects,[('debit','clay',2),('debit','fiber',1),('delivery',),('xp',)])
        f.run('award')
        self.assertEqual(f.s['owcpx_black_xp'],16)
        f.s['owrp_input']=m.CODE;f.run('craft')
        self.assertEqual((f.bag['shim'],f.s[m.PRACTICE],f.s['owcpx_black_xp']),(2,3,24))
        f.bag.update(clay=2,fiber=1);f.s['owrp_input']=m.CODE;f.run('craft')
        self.assertEqual((f.bag['shim'],f.s[m.PRACTICE],f.s['owcpx_black_xp']),(3,3,32))

    def test_repair_reserve_gates_and_no_unpaid_delivery(self):
        for scenario in ('wrap','mold','stage','slot','paid','place','clay'):
            f=Commands(self.files)
            if scenario in ('wrap','clay'):f.bag[scenario]=0
            if scenario=='mold':f.mold=False
            if scenario=='stage':f.s['owzs_stage']=1
            if scenario=='slot':f.slot=False
            if scenario=='paid':f.changed_debit='fiber'
            if scenario=='place':f.place=False
            f.run('craft')
            with self.subTest(scenario=scenario):
                self.assertEqual((f.bag['shim'],f.s[m.PRACTICE],f.s['owcpx_black_xp']),(0,1,0))
                self.assertEqual(f.bag['wrap'],0 if scenario=='wrap' else 1)

    def test_field_shim_consumes_offhand_and_does_not_award(self):
        for condition in ('eligible','healthy','stale','rejoin','foreign','wrong_tool'):
            f=Commands(self.files);f.bag['shim']=1
            if condition=='healthy':f.s[m.WEAR]=3
            if condition=='stale':f.s[m.SEEN]=98
            if condition=='rejoin':f.s['owrp_leaves']=2
            if condition=='foreign':f.location=False
            if condition=='wrong_tool':f.tool=False
            earlier=f.s[m.WEAR];f.run('field/repair')
            with self.subTest(condition=condition):
                self.assertEqual((f.bag['shim'],f.s[m.WEAR]),(0,earlier+3) if condition=='eligible' else (1,earlier))
                self.assertEqual(f.s['owcpx_black_xp'],0)
                self.assertEqual(f.bag['wrap'],1)
            f.run('field/repair')
            if condition=='eligible':self.assertEqual(f.s[m.WEAR],5)


if __name__=='__main__':unittest.main()
