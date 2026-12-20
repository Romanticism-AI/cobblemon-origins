from collections import Counter
from copy import deepcopy
from io import BytesIO
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

import signature_equipment_registry as m


def small(name=None,content=None):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        z.writestr('pack.mcmeta','{"pack":{"pack_format":34,"description":"isolated test"}}')
        if name:z.writestr(name,content or '{}')
    return out.getvalue()


class RegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths=[os.getenv(k) for k in ('ORIGINS_STAGE_II_CATALOG','ORIGINS_CURRENT_RUNTIME_ZIP','ORIGINS_LOCKBANK_V5')]
        if not all(paths):raise unittest.SkipTest('exact catalog, stock runtime and V5 review archive required')
        cls.raw,cls.base,cls.v5=map(lambda p:Path(p).read_bytes(),paths)
        cls.registry=m.Registry(cls.raw,cls.base,cls.v5)

    def test_every_linked_root_has_a_resolved_piece_but_four_names_are_closed(self):
        r=self.registry.report()
        self.assertEqual((r['rootFamilies'],r['familiesWithResolvedPieces'],r['namedPieces'],r['resolvedDesignSlots']),(90,90,106,102))
        self.assertEqual(set(r['unresolved']),{'Decoy Balloon','Crownfin Sword','Resonant Bell','Wraithsilk Mantle'})
        self.assertEqual({i.family for i in self.registry.items.values() if i.model is not None},
                         {f'F{j:03d}' for j in range(1,91)})
        self.assertTrue(r['noNativeGrant'] and r['noEquipActivation'] and r['sources']['noApprovalPromoted'])
        self.assertTrue(all(not row['canEquip'] and not row['custodyVerified'] and not row['recipeIssued']
                            for row in r['descriptors']))
        for row in r['descriptors']:
            if row['label']=='Crownfin Sword':
                self.assertEqual((row['archivalSlotIfUnallocated'],row['proposedStack']),('weapon',None))
            if row['label']=='Decoy Balloon':
                self.assertEqual((row['archivalSlotIfUnallocated'],row['slotPositions']),('offhand',[]))

    def test_exact_two_ring_positions_and_distinct_same_slot_weapon_ids(self):
        g=[self.registry.lookup('origins_signature:f001/'+s) for s in ('stonefist_gauntlets','boulder_mace')]
        self.assertEqual([p.held_hands for p in g],[2,1])
        self.assertEqual([p.slot for p in g],['weapon','weapon'])
        self.assertEqual(g[0].model+2,g[1].model)
        d={r['identity']:r for r in self.registry.report()['descriptors']}
        ring=d['origins_signature:f007/rift_ring']
        self.assertEqual((ring['role'],ring['types'],ring['slotPositions']),('Mage',('Psychic',),['ring_1','ring_2']))
        self.assertNotEqual(ring['model'],427007)
        for k,(slot,q) in m.PILOT.items():
            self.assertEqual((d[k]['slot'],d[k]['grade_pilot']),(slot,q))
        self.assertFalse(d['origins_signature:f033/riveted_oreguard']['stockClassSelectable'])

    def test_each_exact_structural_descriptor_recognized_no_mint_or_alias(self):
        for i in self.registry.items.values():
            if i.slot is None:
                with self.assertRaises(ValueError):i.descriptor()
                continue
            self.assertIs(self.registry.match_design(i.descriptor()),i)
            self.assertIs(self.registry.match_design(i.descriptor(serialized=True)),i)
            sample=i.descriptor()
            sample['components']['minecraft:custom_data'][m.DRAFT_DATA]['owner']='not issued'
            self.assertIsNone(self.registry.match_design(sample))
            for key,bad in (('minecraft:custom_model_data',i.model+1),('minecraft:max_stack_size',64),
                            ('minecraft:item_name','"Altered"')):
                changed=i.descriptor();changed['components'][key]=bad
                self.assertIsNone(self.registry.match_design(changed))
        for unknown in ('origins_signature:f007/stillmind_ring','origins_signature:f003/crown_of_defiance',
                        'origins_signature:f002/balloon_decoy','origins_signature:f012/mage_mantle'):
            with self.assertRaises(ValueError):self.registry.lookup(unknown)

    def test_exact_legacy_identity_dispatch_never_becomes_ours(self):
        prior={'id':'minecraft:amethyst_shard','count':1,'components':{
            'minecraft:custom_model_data':427007,'minecraft:max_stack_size':1,
            'minecraft:custom_data':{'origins_gear':{'family':'F007','id':'rift_ring','rev':1}},
        }}
        self.assertIsNone(self.registry.match_design(prior))
        r=self.registry.report()
        self.assertEqual(r['oldRiftRing']['sha256'],m.RIFT)
        self.assertEqual((len(r['occupied']['stock']),len(r['occupied']['v5'])),(20,20))
        self.assertTrue(set(r['occupied']['stock']['datapacks/'+m.RIFT_MEMBER]['existingSelectors'])>={427007})
        with self.assertRaises(ValueError):m.Registry(self.raw,self.base,self.v5+b' ')

    def test_mutated_role_affinity_slot_batch_and_alias_refused(self):
        sample=json.loads(self.raw)
        for which,mutate in (
            ('role',lambda d:d['registry'][0].update({'class':'Tank'})),
            ('affinity',lambda d:d['registry'][0].update({'types':['Rock','Rock']})),
            ('unknown slot',lambda d:d['batch'][0]['equipment'][0].update({'slot':'off-hand'})),
            ('duplicate',lambda d:d['batch'][1]['equipment'][0].update({'item':d['batch'][0]['equipment'][0]['item']})),
            ('batch duplicate',lambda d:d['batch'][1].update({'id':d['batch'][0]['id']})),
            ('promotion',lambda d:d['registry'][13].update({'approval':'user_approved'})),
            ('current note',lambda d:d['approvedNotes'].pop(6)),
        ):
            with self.subTest(which=which),self.assertRaises(ValueError):
                altered=deepcopy(sample);mutate(altered);m._pieces(altered)
        with self.assertRaises(ValueError):m.Registry(self.raw+b' ',self.base,self.v5)

    def test_actual_cmd_collision_surfaces_and_candidate_range_disjoint(self):
        all_models={p.model for p in self.registry.items.values() if p.model is not None}
        all_slots=all_models|{i+1 for i in all_models}
        self.assertEqual(len(all_slots),204)
        n=min(all_models)
        fixture=[
            ('data/origins/function/test.mcfunction',f'execute if items entity @s weapon.mainhand minecraft:stick[custom_model_data={n}] run return 1'),
            ('assets/minecraft/models/item/heart_of_the_sea.json','{}'),
            ('assets/origins/x.json',json.dumps({'overrides':[{'predicate':{'custom_model_data':n+1}}]})),
            ('assets/origins/x.json',json.dumps({'model':{'type':'minecraft:range_dispatch',
                'property':'minecraft:custom_model_data','entries':[{'threshold':n+1}]}})),
        ]
        for k,s in fixture:
            with self.assertRaises(ValueError):m._audit_pack(small(k,s),all_slots)
        self.assertEqual(m._audit_pack(small(),all_slots)['existingSelectors'],[])
        r=self.registry.report()
        self.assertGreater(Counter(p['role'] for p in r['descriptors'])['Guardian'],0)


if __name__=='__main__':
    unittest.main()
