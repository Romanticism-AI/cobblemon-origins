from copy import deepcopy
from io import BytesIO
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from drop_item_registry import CARRIER,CARRIER_MODEL,RUNTIME_PIN,Registry,audit_pack,canonical

def archive(entries):
    file=BytesIO()
    with ZipFile(file,'w') as z:
        z.writestr('pack.mcmeta','{"pack":{"pack_format":34,"description":"collision fixture"}}')
        for name,value in entries:z.writestr(name,value)
    return file.getvalue()

class CollisionControls(unittest.TestCase):
    slots={641056,641057}
    ids=('origins:drop_f014_wickglass_fragment',)

    def test_json_model_collision_and_fallback_sentinel_collision(self):
        for code in self.slots:
            doc={'overrides':[{'predicate':{'custom_model_data':code},'model':'other:item/model'}]}
            with self.assertRaises(ValueError):
                audit_pack(archive([('assets/minecraft/models/item/echo_shard.json',json.dumps(doc))]),self.ids,self.slots)

    def test_registry_carrier_model_command_and_namespace_conflicts(self):
        for path,body in (
          (CARRIER_MODEL,'{}'),
          ('assets/origins_drop/models/item/unrelated.json','{}'),
          ('data/fixture/function/a.mcfunction',f'execute if items entity @s weapon.mainhand {CARRIER}'),
          ('data/fixture/function/a.mcfunction','execute if items entity @s weapon.mainhand minecraft:paper[custom_model_data=641057]'),
          ('data/fixture/function/a.mcfunction','tellraw @s "origins:drop_f014_wickglass_fragment"'),
        ):
            with self.subTest(path=path,body=body),self.assertRaises(ValueError):
                audit_pack(archive([(path,body)]),self.ids,self.slots)

    def test_unrelated_pairs_and_nonallocated_baseline(self):
        ok=archive([('assets/minecraft/models/item/echo_shard.json',
                     '{"overrides":[{"predicate":{"custom_model_data":430001},"model":"else:item/base"}]}')])
        self.assertEqual([430001],audit_pack(ok,self.ids,self.slots)['existingModelSelectors'])

class PinnedRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths=[os.environ.get(k) for k in ('ORIGINS_STAGE_II_CATALOG','ORIGINS_CURRENT_RUNTIME_ZIP')]
        if paths==[None,None]:raise unittest.SkipTest('supply exact catalog and runtime fixture for integration')
        if None in paths:raise ValueError('both exact fixtures are required')
        cls.raw,cls.runtime=(Path(p).read_bytes() for p in paths)
        cls.registry=Registry(cls.raw,cls.runtime)

    def test_complete_canonical_and_isolated_proposals(self):
        r=self.registry
        self.assertEqual((77,13,153),(len(r.canonical),len(r.proposed),len(r.items)))
        self.assertEqual(154,sum(map(len,r.canonical.values())))
        self.assertEqual(26,sum(map(len,r.proposed.values())))
        self.assertEqual(136,sum(i.origin=='canonical' for i in r.items.values()))
        self.assertEqual(306,len({n for i in r.items.values() for n in (i.model,i.model+1)}))
        self.assertEqual(153,len({i.future_model for i in r.items.values()}))
        pidgey={b.category:b for b in r.proposed['cobblemon:pidgey']}
        amber=pidgey['common_shared'].identity
        self.assertEqual('origins:drop_shared_amber_plumage',amber)
        self.assertTrue(any(b.identity==amber for rows in r.canonical.values() for b in rows))
        self.assertEqual('canonical',r.items[amber].origin)
        self.assertEqual('proposal_only',r.items[pidgey['rare_signature'].identity].origin)
        self.assertEqual(20,len(r.report()['collisionAudit']['exactPacks']))
        self.assertEqual(RUNTIME_PIN,r.report()['sourceRuntimeSha256'])
        for name in ('runtimeEnabled','nativePaymentVerified','artAssigned','nativeCodecVerified'):
            self.assertFalse(r.report()[name])

    def test_bindings_feed_exact_existing_pipeline_but_not_proposals(self):
        r=self.registry
        for key,rows in r.canonical.items():
            mapping,digest=r.policy(key).exact_mapping()
            self.assertEqual({x.label:x.identity for x in rows},mapping)
            self.assertEqual(64,len(digest))
            for item_id in mapping.values():self.assertIsNotNone(r.match_descriptor(r.items[item_id].native_stack()))
        for key in [*r.proposed,'cobblemon:unreviewed','cobblemon:unverified_form']:
            with self.assertRaises(ValueError):r.policy(key)

    def test_candidate_stack_exact_and_proposed_default_refusal(self):
        r=self.registry
        a=next(i for i in r.items.values() if i.origin=='canonical')
        b=next(i for i in r.items.values() if i.origin=='proposal_only')
        self.assertEqual(a,r.match_descriptor(a.native_stack(64)))
        self.assertEqual(a,r.match_descriptor(a.native_serialized_stack(64)))
        self.assertIsNone(r.match_descriptor(b.native_serialized_stack()))
        hybrid=deepcopy(a.native_serialized_stack())
        hybrid['components']['minecraft:max_stack_size']=32
        self.assertIsNone(r.match_descriptor(hybrid))
        self.assertIsNone(r.match_descriptor(b.native_stack()))
        self.assertIsNone(r.match_descriptor(b.native_stack(),allow_proposed='yes'))
        self.assertEqual(b,r.match_descriptor(b.native_stack(),allow_proposed=True))
        mutations=[]
        for key,x in [('id','minecraft:echo_shard'),('count',0),('count',True),('count',65),('extra',0)]:
            v=deepcopy(a.native_stack());v[key]=x;mutations.append(v)
        for key,x in [('minecraft:custom_model_data',a.model+1),('minecraft:item_name',{'text':'Altered'}),
                      ('minecraft:custom_data',{'origins_drop':{'schema':True,'id':a.identity}})]:
            v=deepcopy(a.native_stack());v['components'][key]=x;mutations.append(v)
        for v in mutations:self.assertIsNone(r.match_descriptor(v))
        with self.assertRaises(ValueError):a.native_stack(0)

    def test_deterministic_snapshot_and_bad_pin_rejection(self):
        self.assertEqual(canonical(self.registry.report()),canonical(Registry(self.raw,self.runtime).report()))
        with self.assertRaises(ValueError):Registry(self.raw+b'\n',self.runtime)
        with self.assertRaises(ValueError):Registry(self.raw,self.runtime+b'\n')

if __name__=='__main__':
    unittest.main()
