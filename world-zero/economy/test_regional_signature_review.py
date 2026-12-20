import math,os,unittest
from dataclasses import replace
from pathlib import Path
from collections import Counter
from regional_signature_review import compile_review,review_report,completion_cdf,opportunity_curve
from signature_recipes import (WORLD,REPAIR,Context,quote,_quote_review_math)
CAT=Path(os.environ['ORIGINS_STAGE_II']).read_bytes()
RUNTIME=Path(os.environ['ORIGINS_CURRENT_RUNTIME_ZIP']).read_bytes()
class RegionalSignatureReviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book,cls.sites=compile_review(CAT,(WORLD/'profession_chains.json').read_bytes(),RUNTIME)
    def test_fifteen_five_per_realm_three_bands_and_no_progression_gate(self):
        rows=review_report(self.book,self.sites)['recipes']
        self.assertEqual(Counter(r['realm'] for r in rows),{'Articuno':5,'Zapdos':5,'Moltres':5})
        for realm in REPAIR:
            self.assertEqual({r['grade'] for r in rows if r['realm']==realm},{1,2,3})
        self.assertEqual(len({r['output'] for r in rows}),15)
        self.assertTrue(all(not r['required_for_levels_or_dungeon'] and not r['eligible_for_quote'] and not r['equips_item'] for r in rows))
    def test_every_common_route_and_rare_route_keeps_repairs_and_is_not_payable(self):
        for r in self.book.recipes.values():
            with self.subTest(r=r.output):
                p=r.source
                context=Context(p.realm,True,True,p.profession,r.practice,True,True)
                bag={('material/'+k,p.grade):n for k,n in p.materials}
                reserved,grades,keep=REPAIR[p.realm]
                key=('material/'+reserved,grades[0])
                bag[key]=bag.get(key,0)+keep
                stack=self.book.registry.items[r.common_key].native_stack(p.substitute)
                rare=self.book.registry.items[r.rare_key].native_stack()
                for path,descs in [('common_only',[(0,stack)]),('rare_substitution',[(0,stack),(1,rare)])]:
                    b=bag.copy()
                    plan=_quote_review_math(self.book,r,path,context,bag,descs)
                    self.assertEqual(b,bag)
                    for item,g,n in plan.debits:
                        if (item,g) in b:b[item,g]-=n
                    self.assertGreaterEqual(sum(b.get(('material/'+reserved,g),0) for g in grades),keep)
                    self.assertEqual(plan.gold,0)
                    with self.assertRaisesRegex(ValueError,'regional_review_not_payable'):
                        quote(self.book,r.output,path,context,bag,descs)
                    with self.assertRaises(ValueError):
                        _quote_review_math(self.book,r,path,replace(context,at_exact_workshop=False),bag,descs)
                    with self.assertRaises(ValueError):
                        _quote_review_math(self.book,r,path,context,bag,[(0,stack),(0,stack)])
                with self.assertRaisesRegex(ValueError,'protected repair reserve'):
                    less=bag.copy();less[key]-=keep
                    _quote_review_math(self.book,r,'common_only',context,less,[(0,stack)])
    def test_consumption_bill_expands_real_workshop_dependencies(self):
        rows={r['item']:r for r in review_report(self.book,self.sites)['recipes']}
        # One fitting = one rivet (two copper) plus one additional copper.
        bellows=rows['Basalt Bellows']['minimumResourceBill']
        self.assertEqual(bellows['minimumExternalResourceUnitsConsumed'],{'blackglass_copper':5})
        self.assertEqual(bellows['minimumIntermediateWorkshopOperations'],{'blackglass_rivet':1,'cistern_fitting':1})
        self.assertEqual(bellows['extraSeparateRepairReserveTerminalUnits'],{'blackglass_copper':3})
        wraps=rows['Crosswind Anklets']['minimumResourceBill']
        self.assertEqual(wraps['minimumExternalResourceUnitsConsumed'],{'stormfern_fiber':5})
        self.assertEqual(wraps['extraSeparateRepairReserveTerminalUnits'],{'stormfern_fiber':2})
        for r in rows.values():
            bill=r['minimumResourceBill']
            self.assertTrue(bill['minimumExternalResourceUnitsConsumed'])
            self.assertTrue(bill['excludesFailedGatheringRefiningAndToolWear'])
            self.assertTrue(bill['extraSeparateRepairReserveTerminalUnits'])
    def test_exact_adaptive_distribution_crosschecked_small_enumeration(self):
        # All four outcomes per independent win; compare terminal collection criteria.
        d={(0,False):1.}
        common=.65;rare=.05
        for n in range(10):
            exact=sum(prob for (c,r),prob in d.items() if c>=6 or (r and c>=3))
            self.assertAlmostEqual(exact,completion_cdf(n,6,3,common,rare),places=12)
            next_d={}
            for (c,r),prob in d.items():
                for gain,pg in [(0,1-common),(1,common)]:
                    for drop,pd in [(False,1-rare),(True,rare)]:
                        key=(c+gain,r or drop)
                        next_d[key]=next_d.get(key,0)+prob*pg*pd
            d=next_d
    def test_curve_monotonic_p90_and_no_infinite_rare_gate(self):
        for r in self.book.recipes.values():
            p=r.source;c=r.common_pct/100;rare=r.rare_pct/100
            probabilities=[completion_cdf(n,p.substitute,p.common,c,rare) for n in range(100)]
            self.assertTrue(all(a<=b+1e-13 for a,b in zip(probabilities,probabilities[1:])))
            curve=opportunity_curve(r);q=curve['p90EligibleWinsAdaptive']
            self.assertLess(probabilities[q-1],.9);self.assertGreaterEqual(probabilities[q],.9)
            self.assertLessEqual(curve['expectedEligibleWinsAdaptive'],curve['expectedEligibleWinsCommonOnly'])
            self.assertLessEqual(curve['p90EligibleWinsAdaptive'],25)
            # Zero rares still completes by ordinary collecting.
            self.assertGreater(completion_cdf(80,p.substitute,p.common,c,0),.9999)
if __name__=='__main__':unittest.main()
