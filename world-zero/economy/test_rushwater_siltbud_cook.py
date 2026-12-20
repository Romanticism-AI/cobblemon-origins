from collections import defaultdict
import json
import os
from pathlib import Path
import re
import unittest

import rushwater_siltbud_cook as m


class Commands:
    """Run emitted plant hits and paid Cook actions against bounded fake game facts."""
    def __init__(self,functions):
        self.f=functions;self.s=defaultdict(int);self.actor=17;self.leaves={17:1,44:0}
        self.bags={17:defaultdict(int),44:defaultdict(int)};self.events=[]
        self.slot=True;self.place=True;self.exact=True;self.fail_debit=False
        self.v('#site',m.MARKS,1);self.v('#armed',m.G,1);self.v('#armed',m.XP_GATE,1)

    def key(self,who,o):return (self.actor if who=='@s' else who,o)
    def get(self,who,o):return self.s[self.key(who,o)]
    def v(self,who,o,x):self.s[self.key(who,o)]=x

    def guard(self,text):
        if text.startswith('function '):return self.exact
        if text.startswith('items entity @s '):return not self.slot
        match=re.fullmatch(r'score (\S+) (\w+) (matches (-?\d*)(\.\.)?(-?\d*)|= (\S+) (\w+))',text)
        if not match:raise AssertionError(text)
        who,k,_,a,span,b,r,obj=match.groups();n=self.get(who,k)
        if obj:return n==self.get(r,obj)
        if not span:return n==int(a+b)
        return (not a or n>=int(a)) and (not b or n<=int(b))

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
                field=action[4]
                q=int(re.search(r'quality:(\d)',x)[1])
                bag=self.bags[self.actor]
                if x.startswith('clear '):
                    cost=int(x.rsplit(' ',1)[1])
                    if cost:
                        n=min(cost,bag['bud',q]) if not self.fail_debit else cost-1
                        bag['bud',q]-=n;self.events.append(('pay',self.actor,q,n))
                    else:n=bag['bud',q]
                elif x.startswith('item replace '):
                    n=int(self.place)
                    if n:
                        kind='ration' if 'ration:1b' in x else 'bud'
                        bag[kind,q]+=1;self.events.append(('item',self.actor,kind,q))
                else:raise AssertionError(x)
                self.v('@s',field,n);return False
            return self.command(x)
        if x.startswith('scoreboard players '):
            t=x.split();op=t[2];who=t[3];k=t[4]
            if op=='set':value=int(t[-1])
            elif op=='add':value=self.get(who,k)+int(t[-1])
            elif op=='operation':
                right=self.get(t[6],t[7])
                value={'=':lambda:right,'-=':lambda:self.get(who,k)-right,
                       '+=':lambda:self.get(who,k)+right}[t[5]]()
            else:raise AssertionError(x)
            self.v(who,k,value);return False
        target=re.fullmatch(r'(return run )?function '+m.NS+r':(\S+)',x)
        if target:
            self.run(target[2]);return bool(target[1])
        if x.startswith(('return run tellraw','return 1','return 0')):return True
        if x.startswith(('tellraw ','title ','function origins_private_shore_pith:')):return False
        raise AssertionError(x)

    def run(self,path):
        for line in self.f[m.B+path+'.mcfunction'].decode().splitlines():
            if self.command(line):break

    def hit(self,actor,tick):
        self.actor=actor;self.v('@s','owze_id',actor);self.v('@s','owrp_leaves',self.leaves[actor])
        self.v('#now',m.NOW,tick);self.run('node/take')

    def order(self,q):
        self.v('@s',m.INPUT,q);self.v('@s',m.ROOM,self.get('@s','owrp_leaves'))
        self.v('@s',m.SEEN,100);self.v('#now',m.NOW,100);self.run(f'cook/order/{q}')


@unittest.skipUnless(all(os.getenv(k) for k in ('ORIGINS_SILTBUD_ROOT','ORIGINS_SILTBUD_GEOMETRY','ORIGINS_SILTBUD_PACKS')),
                     'exact authored Rushwater and exact dependency packs required')
class RushwaterCook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_SILTBUD_PACKS'])
        cls.root=Path(os.environ['ORIGINS_SILTBUD_ROOT'])
        cls.native=Path(os.environ['ORIGINS_SILTBUD_GEOMETRY']).read_bytes()
        cls.raw=tuple((p/n).read_bytes() for n in ('ORIGINS-Canonical-Workshops-OFF.zip','Shore-Field-Cook-Scoped-XP-OFF.zip'))
        cls.e=m.bind(cls.root,cls.native);cls.archive=m.compile_pack(cls.e,*cls.raw)
        cls.f=m.files(cls.archive,m.sha(cls.archive))

    def test_exact_native_sites_and_no_existing_stock_or_geometry_claims(self):
        self.assertEqual(self.e['plantStand'],(946,69,596))
        self.assertEqual(len(self.e['footprint']),2)
        self.assertEqual(len(self.e['routesUnchangedDryAndPreview']),14)
        self.assertEqual(self.e['signedRetreatSteps'],29)
        with self.assertRaisesRegex(ValueError,'exact reviewed'):m.bind(self.root,self.native+b' ')
        meta=json.loads(self.f['origins-rushwater-siltbud-cook.json'])
        self.assertTrue(meta['ediblePlantProposal'])
        self.assertFalse(meta['active'] or meta['existingIssuerClaim'] or meta['fishOrFishingAward'])
        self.assertEqual(meta['sharedPools'],1)

    def test_two_hit_shared_lease_quality_capacity_and_depletion(self):
        h=Commands(self.f)
        h.hit(17,100)
        self.assertEqual(h.get('#site',m.OWNER),17)
        h.hit(44,109);self.assertEqual(h.bags[44]['bud',2],0)
        h.hit(17,104);self.assertEqual(h.bags[17]['bud',1],0)
        h.place=False;h.hit(17,110)
        self.assertEqual(h.get('#site',m.WAIT),0)
        self.assertEqual(h.get('#site',m.OWNER),17)
        h.place=True;h.hit(17,111)
        self.assertEqual(h.bags[17]['bud',2],1)
        self.assertEqual((h.get('#site',m.OWNER),h.get('#site',m.WAIT)),(0,700))
        h.hit(44,133);self.assertEqual(h.bags[44]['bud',1],0)
        h.v('#site',m.WAIT,0);h.hit(44,800);h.hit(44,820)
        self.assertEqual(h.bags[44]['bud',1],1)
        self.assertEqual(h.get('@s',m.WITNESS),44)
        self.assertIn(b'scoreboard players add #site owrc_wait 0',self.f[m.B+'load.mcfunction'])
        self.assertNotIn(b'scoreboard players set #site owrc_wait 0',self.f[m.B+'load.mcfunction'])

    def test_duplicate_marker_and_rejoin_do_not_continue_previous_lease(self):
        h=Commands(self.f);h.v('#site',m.MARKS,2);h.hit(17,98)
        self.assertEqual(h.get('#site',m.OWNER),0)
        h.v('#site',m.MARKS,1);h.hit(17,100)
        h.leaves[17]+=1;h.hit(17,110)
        self.assertEqual(h.bags[17]['bud',2],0)
        self.assertEqual(h.get('#site',m.LAST),110)
        h.hit(17,120);self.assertEqual(h.bags[17]['bud',2],1)

    def test_cook_exact_quality_paid_repeat_and_no_reward_on_partial(self):
        h=Commands(self.f);h.bags[17]['bud',1]=1;h.bags[17]['bud',2]=3
        h.order(1);self.assertEqual(h.bags[17]['ration',1],0)
        h.fail_debit=True;h.order(2)
        self.assertEqual(h.bags[17]['ration',2],0)
        self.assertEqual(h.get('@s',m.XP),0)
        h.fail_debit=False;h.order(2)
        self.assertEqual((h.bags[17]['bud',2],h.bags[17]['ration',2],h.get('@s',m.XP)),(0,1,14))
        h.run('cook/award/2');self.assertEqual(h.get('@s',m.XP),14)
        h.bags[17]['bud',1]=2;h.order(1)
        self.assertEqual((h.bags[17]['ration',1],h.get('@s',m.XP),h.get('@s',m.PRACTICE)),(1,20,2))
        for q,n in ((1,2),(2,3)):
            self.assertIn(f'food={{nutrition:{n},'.encode(),self.f[m.B+f'cook/deliver/{q}.mcfunction'])
            self.assertNotIn(b'give @s',self.f[m.B+f'cook/award/{q}.mcfunction'])


if __name__=='__main__':unittest.main()
