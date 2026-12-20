from collections import defaultdict
import json
import os
from pathlib import Path
import re
import unittest

import ember_scrape_sootcap_cook as m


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
                        kind='ration' if 'crumble:1b' in x else 'bud'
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


@unittest.skipUnless(all(os.getenv(k) for k in ('ORIGINS_SOOTCAP_ROOT','ORIGINS_SOOTCAP_GEOMETRY','ORIGINS_SOOTCAP_PACKS')),
                     'exact Ember Scrape and V5 archives required')
class SootcapCook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_SOOTCAP_PACKS'])
        cls.root=Path(os.environ['ORIGINS_SOOTCAP_ROOT'])
        cls.native=Path(os.environ['ORIGINS_SOOTCAP_GEOMETRY']).read_bytes()
        cls.raw=tuple((p/n).read_bytes() for n in ('ORIGINS-Canonical-Workshops-OFF.zip','Shore-Field-Cook-Scoped-XP-OFF.zip'))
        cls.e=m.bind(cls.root,cls.native);cls.archive=m.compile_pack(cls.e,*cls.raw)
        cls.f=m.files(cls.archive,'32c5fdc6cfa660bdfa5cd84c0b1f81c7e87123f021ad119fdd742a3167531255')

    def test_exact_native_footprint_and_dry_retreat(self):
        self.assertEqual(self.e['stand'],(-1014,87,631))
        self.assertEqual(self.e['quietLedgeSteps'],7)
        self.assertEqual((self.e['eastJoinSteps'],self.e['westJoinSteps']),(56,41))
        self.assertEqual(self.e['fluidCellsWritten'],0)
        self.assertEqual(sum(map(len,self.e['dryDistancesUnchanged'])),49)
        self.assertEqual(self.e['footprint'],[((-1015,86,631),'podzol'),((-1015,87,631),'brown_mushroom')])
        with self.assertRaisesRegex(ValueError,'exact reviewed'):m.bind(self.root,self.native+b' ')
        meta=json.loads(self.f['origins-ember-scrape-sootcap-cook.json'])
        self.assertFalse(meta['active'] or meta['existingIssuerClaim'] or meta['fishOrFishingAward'])
        self.assertIn(b'execute if entity @a run return 0',self.f[m.B+'operator/plant.mcfunction'])
        self.assertNotIn(b' setblock ',self.f[m.B+'load.mcfunction']+self.f[m.B+'tick.mcfunction'])

    def test_exact_three_taps_all_grades_and_the_shared_lease(self):
        for t2,t3,grade in ((108,116,3),(106,114,2),(106,112,1),(107,118,3),(111,122,3)):
            with self.subTest(times=(t2,t3),grade=grade):
                h=Commands(self.f);h.hit(17,100)
                h.hit(44,105);self.assertEqual(h.get('#site',m.OWNER),17)
                h.hit(17,t2);self.assertEqual(sum(h.bags[17].values()),0)
                self.assertEqual(h.get('#site',m.TAPS),2)
                h.hit(17,t3)
                self.assertEqual(h.bags[17]['bud',grade],1)
                self.assertEqual((h.get('#site',m.OWNER),h.get('#site',m.WAIT)),(0,840))
                h.hit(44,t3+18);self.assertEqual(sum(h.bags[44].values()),0)

    def test_rejoined_actor_marker_and_failed_delivery_fence(self):
        h=Commands(self.f);h.v('#site',m.MARKS,2);h.hit(17,95)
        self.assertEqual(h.get('#site',m.OWNER),0)
        h.v('#site',m.MARKS,1);h.hit(17,100);h.hit(17,108);h.leaves[17]+=1;h.hit(17,116)
        self.assertEqual(h.get('#site',m.TAPS),1)
        h.hit(17,124);h.place=False;h.hit(17,132)
        self.assertEqual(h.get('#site',m.WAIT),0)
        self.assertEqual(h.get('#site',m.TAPS),2)
        self.assertEqual(sum(h.bags[17].values()),0)
        h.place=True;h.hit(17,133)
        self.assertEqual(h.bags[17]['bud',3],1)
        self.assertIn(b'scoreboard players add #site owsc_wait 0',self.f[m.B+'load.mcfunction'])
        self.assertNotIn(b'scoreboard players set #site owsc_wait 0',self.f[m.B+'load.mcfunction'])

    def test_same_grade_paid_food_repeats_and_partial_failure_awards_nothing(self):
        h=Commands(self.f);h.bags[17]['bud',2]=2;h.bags[17]['bud',3]=4
        h.order(2);self.assertEqual(h.bags[17]['bud',2],2);self.assertEqual(h.bags[17]['ration',2],0)
        h.fail_debit=True;h.order(3)
        self.assertEqual((h.bags[17]['ration',3],h.get('@s',m.XP)),(0,0))
        h.fail_debit=False;h.bags[17]['bud',3]=3;h.order(3)
        self.assertEqual((h.bags[17]['bud',3],h.bags[17]['ration',3],h.get('@s',m.XP)),(0,1,20))
        h.run('cook/award/3');self.assertEqual(h.get('@s',m.XP),20)
        h.bags[17]['bud',2]=3;h.order(2)
        self.assertEqual((h.bags[17]['ration',2],h.get('@s',m.XP),h.get('@s',m.PRACTICE)),(1,30,2))
        for q,n in ((1,1),(2,2),(3,3)):
            native=self.f[m.B+f'cook/deliver/{q}.mcfunction']
            self.assertIn(f'food={{nutrition:{n},'.encode(),native)
            self.assertIn(b'eat_seconds:2.4f',native)
            self.assertNotIn(b'effect give',native)


if __name__=='__main__':unittest.main()
