import json
import os
from dataclasses import replace
from copy import deepcopy
from pathlib import Path
import unittest

from signature_recipes import Context, PROPOSALS, REPAIR, WORLD, compile_recipes, quote, report, _quote_review_math

CAT=Path(os.environ['ORIGINS_STAGE_II'])
RUNTIME=Path(os.environ['ORIGINS_CURRENT_RUNTIME_ZIP']).read_bytes()
WORK=(WORLD/'profession_chains.json').read_bytes()


class SignatureRecipeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=CAT.read_bytes()
        cls.book=compile_recipes(cls.raw,WORK,RUNTIME)
        cls.recipes=tuple(cls.book.recipes.values())

    @staticmethod
    def context(r):
        return Context(r.source.realm,True,True,r.source.profession,r.practice,True,True)

    def stock(self,r):
        p=r.source
        bag={}
        bag.update({('material/'+k,p.grade):n for k,n in p.materials})
        reserved,gs,need=REPAIR[p.realm]
        key=('material/'+reserved,gs[0])
        bag[key]=bag.get(key,0)+need
        return bag

    def descriptors(self,r,include_rare=True,offset=0):
        registry=self.book.registry
        rows=[(offset,registry.items[r.common_key].native_stack(r.source.substitute))]
        if include_rare:
            rows.append((offset+1,registry.items[r.rare_key].native_stack()))
        return rows

    def plan(self,r,path,context,stock,descriptors=None):
        if descriptors is None:
            descriptors=self.descriptors(r)
        if r.blockers: # exercise exact draft arithmetic separately from public availability
            return _quote_review_math(self.book,r,path,context,stock,descriptors)
        return quote(self.book,r.output,path,context,stock,descriptors)

    def test_exact_roster_and_two_sources_for_every_pilot(self):
        for r in self.recipes:
            with self.subTest(r=r.output):
                stock=self.stock(r);copy=stock.copy();c=self.context(r)
                cheap=self.plan(r,'rare_substitution',c,stock)
                slow=self.plan(r,'common_only',c,stock)
                self.assertEqual(stock,copy)
                self.assertEqual((cheap.output,cheap.species,cheap.slot,cheap.gold),
                                 (slow.output,slow.species,slow.slot,0))
                self.assertIn((r.common_key,0,r.source.common),cheap.debits)
                self.assertIn((r.rare_key,0,1),cheap.debits)
                self.assertNotIn((r.rare_key,0,1),slow.debits)
                self.assertIn((r.common_key,0,r.source.substitute),slow.debits)
                descriptors=self.descriptors(r,False)
                self.assertEqual(self.plan(r,'common_only',c,stock,descriptors),slow)
                with self.assertRaisesRegex(ValueError,'exact stock'):
                    self.plan(r,'rare_substitution',c,stock,descriptors)

    def test_cross_recipe_descriptors_are_not_substitutes(self):
        a,z,_=self.recipes
        with self.assertRaisesRegex(ValueError,'exact stock'):
            self.plan(a,'common_only',self.context(a),self.stock(a),self.descriptors(z))
        with self.assertRaisesRegex(ValueError,'exact stock'):
            self.plan(a,'rare_substitution',self.context(a),self.stock(a),
                      self.descriptors(a,False)+self.descriptors(z,offset=2))

    def test_registry_identity_spoofs_and_proposed_items_refused(self):
        for r in self.recipes:
            exact=self.descriptors(r)
            rare=exact[1][1]
            ident=r.rare_key
            for key,new in (
                ('minecraft:custom_model_data',rare['components']['minecraft:custom_model_data']+1),
                ('minecraft:item_name',{'text':'Forged '+r.rare_name}),
                ('minecraft:custom_data',{'origins_drop':{'schema':1,'id':r.common_key}}),
                ('minecraft:custom_data',{'origins_drop':{'schema':1,'id':'drop/'+r.source.family.lower()+'/rare_signature/x'}}),
            ):
                candidate=deepcopy(rare)
                candidate['components'][key]=new
                with self.subTest(r=ident,key=key,new=new), self.assertRaisesRegex(ValueError,'spoofed'):
                    self.plan(r,'rare_substitution',self.context(r),self.stock(r),[exact[0],(1,candidate)])
            self.assertEqual({r.common_name:r.common_key,r.rare_name:r.rare_key},
                             self.book.registry.policy('cobblemon:'+r.source.species).exact_mapping()[0])
        r=self.recipes[0]
        draft=next(i for i in self.book.registry.items.values() if i.origin=='proposal_only')
        with self.assertRaisesRegex(ValueError,'noncanonical'):
            self.plan(r,'common_only',self.context(r),self.stock(r),self.descriptors(r)+[(2,draft.native_stack())])
        with self.assertRaisesRegex(ValueError,'invalid exact material'):
            materials=self.stock(r);materials[r.common_key,0]=64
            self.plan(r,'common_only',self.context(r),materials,[])

    def test_split_canonical_stock_is_counted_once_per_native_slot(self):
        r=self.recipes[0]
        stack=self.book.registry.items[r.common_key].native_stack(6)
        exact=self.plan(r,'common_only',self.context(r),self.stock(r),[(14,stack),(19,stack)])
        self.assertIn((r.common_key,0,12),exact.debits)
        for values in ([(14,stack),(14,stack)],[(True,stack),(19,stack)],[(36,stack),(19,stack)]):
            with self.subTest(values=values),self.assertRaisesRegex(ValueError,'snapshot slot'):
                self.plan(r,'common_only',self.context(r),self.stock(r),values)

    def test_role_capacity_court_and_local_mastery_are_rechecked_in_plan(self):
        a,z,m=self.recipes
        for r, overrides in ((a, {'forge_qualified': False}), (z, {'paid_local_practice': 0}),
                             (m, {'paid_local_practice': 2}), (m, {'realm': 'Zapdos'}),
                             (z, {'profession': 'Artisan'}), (a, {'at_exact_workshop': False}),
                             (a, {'arrival_complete': False}), (m, {'has_output_capacity': False})):
            with self.subTest(overrides=overrides), self.assertRaisesRegex(ValueError,'unqualified'):
                self.plan(r,'common_only',replace(self.context(r),**overrides),self.stock(r))

    def test_preserves_actual_repair_path(self):
        for r in self.recipes:
            p=r.source
            held=self.stock(r)
            reserved,grades,keep=REPAIR[p.realm]
            del held[('material/'+reserved,grades[0])]
            # Even plentiful high-grade Fittings cannot be counted as the reserved wear-1 Q1 Fitting.
            if p.realm=='Moltres':
                held[('material/'+reserved,3)]=5
            if p.realm=='Articuno':
                held[('material/'+reserved,2)]=2
            if p.realm=='Zapdos':
                held[('material/'+reserved,2)]=1
            with self.subTest(realm=p.realm), self.assertRaisesRegex(ValueError,'repair reserve'):
                self.plan(r,'common_only',self.context(r),held)
            live=self.stock(r)
            debits=self.plan(r,'common_only',self.context(r),live).debits
            for key,grade,count in debits:
                if key.startswith('material/'):
                    live[key,grade]-=count
            self.assertGreaterEqual(sum(live.get(('material/'+reserved,g),0) for g in grades),keep)

    def test_preserved_optional_grade_identity(self):
        _,z,_=self.recipes
        stock=self.stock(z)
        stock.pop(('material/stormfern_fiber',2))
        stock[('material/stormfern_fiber',1)]=10
        with self.assertRaisesRegex(ValueError,'exact stock'):
            self.plan(z,'common_only',self.context(z),stock)
        stock[('material/stormfern_fiber',3)]=1
        self.assertIn(('material/stormfern_fiber',3,1),self.plan(z,'common_only',self.context(z),stock).debits)

    def test_compiler_rejects_conflicting_proposed_graph(self):
        a,z,m=PROPOSALS
        for bad in (replace(a,item=z.item),replace(a,slot='ring'),replace(a,species='aron'),
                    replace(a,common=4),replace(a,profession='Blacksmith'),replace(a,grade=True),
                    replace(a,materials=(('frostpine_timber',1),('stormfern_fiber',1))),
                    replace(a,materials=(('frostpine_timber',1),('frostpine_timber',1)))):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                compile_recipes(self.raw,WORK,RUNTIME,(bad,z,m))
        with self.assertRaises(ValueError):
            compile_recipes(self.raw,WORK,RUNTIME,(a,a,m))
        with self.assertRaises(ValueError):
            compile_recipes(self.raw,WORK+b' ',RUNTIME)
        with self.assertRaises(ValueError):
            compile_recipes(self.raw+b' ',WORK,RUNTIME)
        with self.assertRaises(ValueError):
            compile_recipes(self.raw,WORK,RUNTIME+b' ')

    def test_public_quote_refuses_unearnable_and_reserved_pilot(self):
        a,z,m=self.recipes
        self.assertEqual(a.paid_practice_sources,('frostiron_brace',))
        self.assertEqual(m.paid_practice_sources,('cistern_fitting',))
        self.assertEqual(z.paid_practice_sources,())
        self.assertEqual(z.blockers,('no_local_paid_practice_source','pilot_equipment_role_reserved'))
        for path in ('common_only','rare_substitution'):
            with self.assertRaisesRegex(ValueError,'no_local_paid_practice_source'):
                quote(self.book,z.output,path,self.context(z),self.stock(z),self.descriptors(z))
            for r in (a,m):
                self.assertEqual(quote(self.book,r.output,path,self.context(r),self.stock(r),self.descriptors(r)),
                                 self.plan(r,path,self.context(r),self.stock(r)))

    def test_dry_report_never_implies_runtime_border_or_level_gate(self):
        receipt=report(self.book)
        self.assertFalse(receipt['activated'] or receipt['native_issuance'])
        for row in receipt['recipes']:
            self.assertFalse(row['grants_practice'] or row['required_for_levels_or_dungeon'] or row['equips_item'])
            self.assertEqual(row['gold'],0)
            self.assertEqual(row['canonical_stage_ii_status'],'agent_reviewed')
            self.assertLess(row['expected_eligible_victories_common_only'],row['expected_eligible_victories_for_rare_alone'])
            self.assertEqual(len(row['rare_substitution']),2)
        self.assertEqual(json.loads(json.dumps(receipt))['recipes'][1]['hunt'],'Reedglass Fracture Lee')


if __name__=='__main__':
    unittest.main()
