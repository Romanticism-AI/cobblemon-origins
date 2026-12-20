"""Exact original counterexample and exhaustive emitted-helper equivalence."""
from collections import defaultdict
from itertools import product
import json
import os
from pathlib import Path
import re
import unittest

import stormfern_usable_repair_reserve as m


class Commands:
    """Interpret only the actual reserve functions, never exchange inventory."""
    def __init__(self,functions,wear,wraps,fibers,tool,issued=True):
        self.functions=functions;self.values=defaultdict(int)
        self.values['@s',m.WEAR]=wear
        self.values['#cut_uses','owrp_reserve']=3
        self.stock={m.TOOL:int(tool)}
        self.stock.update({m.WRAP[q]:wraps[q-1] for q in (1,2,3)})
        self.stock.update({m.FIBER[q]:fibers[q-1] for q in (1,2,3)})
        self.issued=issued

    def match(self,n,r):
        if '..' not in r:return n==int(r)
        lo,hi=r.split('..',1)
        return (not lo or int(lo)<=n) and (not hi or n<=int(hi))

    def guard(self,cond):
        if cond.startswith('function '):return self.run(cond.rsplit(':',1)[1])
        if cond=='entity @s[tag=owrh.issued2]':return self.issued
        hit=re.fullmatch(r'score (\S+) (\S+) matches (\S+)',cond)
        if hit:return self.match(self.values[hit[1],hit[2]],hit[3])
        raise AssertionError(cond)

    def line(self,x):
        if x.startswith('execute '):
            cond,x=x[8:].split(' run ',1)
            while cond.startswith(('if ','unless ')):
                mode,cond=cond.split(' ',1)
                end=re.search(' (?:if |unless )',cond)
                pred=cond[:end.start()] if end else cond
                cond=cond[end.start()+1:] if end else ''
                if self.guard(pred)!=(mode=='if'):return None
            if cond:
                data=cond.split()
                assert data[:4]==['store','result','score','@s'] and x.startswith('clear @s ') and x.endswith(' 0'),(cond,x)
                self.values['@s',data[4]]=self.stock[x[9:-2]]
                return None
            return self.line(x)
        if x.startswith('scoreboard players '):
            args=x.split();verb=args[2];key=(args[3],args[4]);n=self.values[key]
            if verb=='set':n=int(args[-1])
            elif verb=='remove':n-=int(args[-1])
            elif verb=='operation':
                r=self.values[args[6],args[7]]
                n={'=':lambda:r,'+=':lambda:n+r,'%=':lambda:n%r,'/=':lambda:n//r}[args[5]]()
            else:raise AssertionError(x)
            self.values[key]=n;return None
        if x.startswith('function '):
            self.run(x.rsplit(':',1)[1]);return None
        if x.startswith('return run function '):return self.run(x.rsplit(':',1)[1])
        if x=='return 1':return True
        if x=='return 0':return False
        raise AssertionError(x)

    def run(self,key):
        for line in self.functions[m.P+key+'.mcfunction'].decode().splitlines():
            done=self.line(line)
            if done is not None:return done
        return None


def direct_routes(wear,wraps,fibers,q,tool):
    """Exhaustive independent enumeration of remaining states (not the modulo formula)."""
    result=[]
    for stock in (wraps,fibers):
        expanded=[grade for grade,count in enumerate(stock,1) for _ in range(count)]
        candidate=next((g for g in expanded if g>=q),None)
        if candidate is None:return False
        expanded.remove(candidate);result.append(expanded)
    at,available=wear,len(result[1])
    while True:
        for grade in result[0]:
            if at+(6+2*grade)<=12:return True
        if available>=2:return True
        if not tool or at<3:return False
        at-=3;available+=1


@unittest.skipUnless(os.getenv('ORIGINS_USABLE_STORMFERN_PACKS'),'exact scoped Workshop, Stormfern and Shore packs required')
class Reserves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_USABLE_STORMFERN_PACKS'])
        cls.raw=tuple((p/name).read_bytes() for name in ('ORIGINS-Canonical-Workshops-OFF.zip',
            'ORIGINS-Canonical-Stormfern-OFF.zip','Shore-Field-Cook-Scoped-XP-OFF.zip'))
        cls.old=m.read(cls.raw[0],m.WORKSHOP)
        w,s=m.build(*cls.raw)
        cls.f=m.read(w,'75cd0c64644de79fa84bc9fe9487f9ef519c34d93f49b495dafe6790ad1eb016')
        cls.peer=m.read(s,'75953b082928e9a742c781d2f3c2667530083017d117b36649712ac7c6792b45')

    def test_exact_predecessor_failed_to_keep_a_usable_wrap(self):
        params=(2,(1,0,1),(1,0,0),True)
        self.assertTrue(Commands(self.old,*params).run('safety/stormfern_reserve'))
        self.assertFalse(Commands(self.f,*params).run(m.RESERVE+'/grade/1'))
        for wear in (1,2,4,5,7,8,10,11):
            if wear>=6:continue  # two future cuts legitimately buy a Q1 Wrap
            self.assertFalse(Commands(self.f,wear,(1,0,1),(1,0,0),True).run(m.RESERVE+'/grade/1'))
        self.assertTrue(Commands(self.f,2,(1,1,0),(1,0,0),False).run(m.RESERVE+'/grade/1'))

    def test_all_small_states_match_independent_repair_walk_and_nothing_is_spent(self):
        for wear,counts,q,tool in product(range(13),product((0,1),repeat=6),(1,2,3),(False,True)):
            wraps,fibers=counts[:3],counts[3:]
            expected=direct_routes(wear,wraps,fibers,q,tool)
            model=m.projected(wear,wraps,fibers,q,tool)
            runner=Commands(self.f,wear,wraps,fibers,tool);initial=runner.stock.copy()
            self.assertEqual(model,expected,(wear,wraps,fibers,q,tool))
            self.assertEqual(runner.run(m.RESERVE+f'/grade/{q}'),expected,(wear,wraps,fibers,q,tool))
            self.assertEqual(runner.stock,initial)

    def test_exact_lowest_eligible_and_no_future_stock_without_actual_tool(self):
        self.assertFalse(m.projected(5,(1,0,1),(2,0,0),1,False))
        self.assertTrue(m.projected(5,(1,0,1),(2,0,0),1,True))
        self.assertTrue(m.projected(6,(1,0,1),(1,0,0),1,True))
        self.assertTrue(m.projected(2,(1,1,1),(0,1,0),2,False))
        self.assertTrue(m.projected(2,(1,0,1),(0,0,1),3,False))
        self.assertFalse(m.projected(100,(1,0,1),(1,0,0),1,True))
        self.assertTrue(Commands(self.f,0,(0,0,0),(0,0,0),False,False).run(m.RESERVE+'/grade/1'))

    def test_paid_and_inspect_hook_only_and_shore_commands_untouched(self):
        touched={k for k in self.old if self.old[k]!=self.f[k]}
        exact={m.P+'load.mcfunction'}|{m.P+f'craft/{b}reedlock_poultice/{q}.mcfunction'
                                       for b in ('','check/') for q in (1,2,3)}
        self.assertEqual(touched,exact)
        for x in touched-{m.P+'load.mcfunction'}:
            old=self.old[x].decode().splitlines();new=self.f[x].decode().splitlines()
            self.assertEqual(len(old),len(new))
            self.assertEqual(sum(a!=b for a,b in zip(old,new,strict=True)),1)
            self.assertTrue(any(m.RESERVE+'/grade/' in cmd for cmd in new))
        old=m.read(self.raw[2],m.SHORE)
        self.assertEqual({k for k in old if old[k]!=self.peer[k]},
            {'origins-shore-cook-paid-delivery.json','origins-shore-cook-profession-xp.json'})
        with self.assertRaisesRegex(ValueError,'exact scoped'):m.build(self.raw[0]+b' ',*self.raw[1:])


if __name__=='__main__':unittest.main()
