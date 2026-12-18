"""Known OFF-only composition witness; no server, grants, stock discard or runtime activation."""
from dataclasses import dataclass,field
from hashlib import sha256
import os,re
from pathlib import Path
from unittest import TestCase

from gathering_practice_candidate import LANES,SOURCE,WORLD,fenced
from gathering_wear_candidate import COST,replace

KNOWN={
    'Tools':'795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3',
    'Stormfern':'544e058ca4ddcbe87607955d4eeb533695bd57440cb7912f5f1eaa45f681232b',
    'Workshops':'aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562',
    'Starter-Service':'8c56511feb8251dfa684b29533e56b82882f0c921a5da43ac631015e81b56d86',
}
DEFERRED='4215de02b389fa4567aa7c8d536b332802d41768c4b5666753f6dd0e244384d6'

def offworld(name,suffix):
    rows=[v.decode() for k,v in name.items() if k.endswith('/'+suffix+'.mcfunction')]
    if len(rows)!=1:raise ValueError('exact function not unique: '+suffix)
    return rows[0]

@dataclass
class Account:
    wear:int=12
    fibre:int=0  # Scenario deliberately contains only native, timing-earned Q3 Fibre.
    wraps:list=field(default_factory=lambda:[0,0,0])
    artisan:int=0
    paid_service:bool=False
    poultice:int=0
    def cut(self,lower=COST):
        return self.wear>=lower
    def complete(self,n):
        for _ in range(n):
            assert self.cut()
            self.wear-=COST;self.fibre+=1
    def wrap(self,grade):
        assert self.fibre>=2 and self.artisan>=(0,1,3)[grade-1]
        self.fibre-=2;self.wraps[grade-1]+=1;self.artisan+=1
    def apply(self,grade,first=False):
        gain=(8,10,12)[grade-1]
        if self.wear+gain>12 or self.wraps[grade-1]<1 or first==self.paid_service:return False
        self.wraps[grade-1]-=1;self.wear+=gain;self.paid_service=True
        return True
    def q1_poultice(self):
        assert self.fibre>=1 and sum(self.wraps)>=1
        assert sum(self.wraps)-1>=1 or (self.fibre-1+self.wear//COST)>=2
        i=next(i for i,n in enumerate(self.wraps) if n)
        self.wraps[i]-=1;self.fibre-=1;self.poultice+=1

def can_fund_one_repair(wear, fibre, retained):
    # Only the known cost/value table. Legal natural renewals are assumed
    # eventually available; this is stock reachability, not a fairness proof.
    return any(
        any(count>0 and wear-COST*cuts+gain<=12 for count,gain in zip(retained,(8,10,12)))
        or (fibre+cuts>=2 and wear-COST*cuts+8<=12)
        for cuts in range(wear//COST+1))

def trace(apply_alchemy=True):
    a=Account()
    a.complete(4)
    a.wrap(1);a.wrap(1)
    assert a.apply(1,first=True)
    a.complete(2);a.wrap(1)
    assert a.apply(1)
    a.complete(3);a.wrap(3)
    if apply_alchemy:a.q1_poultice()
    return a

class StormfernGradeReserve(TestCase):
    def test_real_recipe_and_repair_trace_no_discard_no_stock_injection(self):
        a=trace()
        self.assertEqual((a.wear,a.fibre,a.wraps,a.artisan,a.poultice),(1,0,[0,0,1],4,1))
        self.assertFalse(a.cut()) # Same minimum by exact deferred hit and commit.
        self.assertFalse(a.apply(3))
        self.assertTrue(a.cut(1)) # Historical genuine single strike is a way to zero.
        a.wear-=1
        self.assertTrue(a.apply(3))
        self.assertEqual((a.wear,a.fibre,a.wraps),(12,0,[0,0,0]))

    def test_payable_reserve_blocks_this_sink_without_scorning_genuine_future_fiber(self):
        before=trace(apply_alchemy=False)
        self.assertEqual((before.wear,before.fibre,before.wraps),(1,1,[1,0,1]))
        self.assertTrue(can_fund_one_repair(before.wear,before.fibre,before.wraps))
        # Q1 Alchemy pays lowest eligible Wrap and exactly one Fiber.
        after=trace()
        self.assertFalse(can_fund_one_repair(after.wear,after.fibre,after.wraps))
        self.assertTrue(can_fund_one_repair(3,1,[0,0,0])) # one future cut funds cheap Q1
        self.assertTrue(can_fund_one_repair(3,0,[0,0,1])) # one future cut reaches zero
        self.assertFalse(can_fund_one_repair(4,0,[0,0,1])) # one future cut leaves 1, then stalls
        self.assertTrue(can_fund_one_repair(4,0,[0,1,0])) # same one cut leaves 1, Q2 fits
        self.assertFalse(can_fund_one_repair(1,1,[0,0,1])) # crafting Q3 alone can still leave stranded material
        self.assertEqual([12-w for w in (1,2)],[11,10]) # prospective clipped gains, not activated

    def exact(a):
        fixture=os.environ.get('ORIGINS_REVIEWED_GATHERING_REHEARSAL')
        if not fixture:a.skipTest('optional exact archival source needed')
        raw=Path(fixture).read_bytes()
        a.assertEqual(sha256(raw).hexdigest(),SOURCE)
        archive=fenced(raw)
        out={}
        for label,h in KNOWN.items():
            v=archive[WORLD+'ORIGINS-Canonical-'+label+'-OFF.zip']
            a.assertEqual(sha256(v).hexdigest(),h)
            out[label]=fenced(v)
            if label=='Stormfern':
                deferred=replace(v,LANES[1])
                a.assertEqual(sha256(deferred).hexdigest(),DEFERRED)
                out['Deferred']=fenced(deferred)
        return out

    def test_exact_archived_mixed_grade_reserve_and_deferred_boundaries(self):
        f=self.exact()
        stock,deferred,work,service,tools=[f[n] for n in ('Stormfern','Deferred','Workshops','Starter-Service','Tools')]
        self.assertIn('scoreboard players set @s owrh_uses2 12',offworld(tools,'init/zapdos'))
        self.assertIn('scoreboard players remove @s owrh_uses2 1',offworld(stock,'wear'))
        self.assertNotIn('scoreboard players remove @s owrh_uses2',offworld(deferred,'wear'))
        hits=[(k,v.decode()) for k,v in deferred.items() if '/function/hit/' in k]
        self.assertEqual(len(hits),3)
        for k,hit in hits:
            self.assertIn('owrh_uses2 matches 1..12',stock[k].decode())
            self.assertIn('owrh_uses2 matches 3..12',hit)
        for fn in (v.decode() for k,v in deferred.items() if '/function/finish/' in k):
            self.assertIn('owrh_uses2 matches 3..12',fn)
            self.assertIn('scoreboard players remove @s owrh_uses2 3',fn)
            self.assertLess(fn.index('owxsf_result matches 1'),fn.index('owrh_uses2 3'))
        for q in (1,3):
            w=offworld(work,f'craft/stormfern_wrap/{q}')
            self.assertIn('owrp_count matches 2..',w)
            self.assertIn('quality:3}},custom_model_data=423231',w)
            self.assertIn(f'key:"stormfern_wrap",quality:{q}',w)
        self.assertIn('owrp_2_art matches 3..',offworld(work,'craft/stormfern_wrap/3'))
        alchemy=offworld(work,'craft/reedlock_poultice/1')
        self.assertIn('origins_professions:safety/stormfern_reserve',alchemy)
        wraps=[re.search('quality:([123])',l)[1] for l in alchemy.splitlines()
               if 'run clear @s' in l and 'key:"stormfern_wrap"' in l and l.endswith('1')]
        self.assertEqual(wraps,['1','2','3'])
        reserve=offworld(work,'safety/stormfern_reserve')
        self.assertIn('scoreboard players set @s owrp_reserve -1',reserve)
        self.assertIn('owrp_reserve matches 1.. run return 1',reserve)
        self.assertLess(reserve.index('owrp_reserve matches 1..'),reserve.index('owrp_reserve = @s owrh_uses2'))
        self.assertIn('owrh_uses2 matches 0..0',offworld(stock,'service/grade/3'))
        first=offworld(service,'finish/zapdos')
        self.assertIn('quality:3}},custom_model_data=423241] run scoreboard players set @s owxw_restore 12',first)
        self.assertIn('owxw_after matches 0..12',first)
