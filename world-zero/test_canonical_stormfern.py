from copy import deepcopy
import json
import os
from pathlib import Path
import unittest

import canonical_stormfern as fern
from profession_chains import BASE, pred

EVIDENCE=os.environ.get('ORIGINS_EVIDENCE_ROOT')


def fern_test_fixture():
    nodes=[dict(id=key,host=host,feet=feet,soil='moss_block',floor='moss_block')
           for key,host,feet in fern.ANCHORS]
    court=dict(code=2,anchor=(672,79,290),
               pad=[(x,78,z,'andesite') for x in range(671,674) for z in range(289,292)])
    return nodes,court


class StormfernTests(unittest.TestCase):
    def test_empty_pack_never_works(self):
        f=fern.build()
        self.assertEqual(set(f),{'load','tick'})
        self.assertIn('scoreboard players set #armed owxsf_gate 0',f['load'])
        self.assertEqual(f['tick'],'return 0\n')

    def test_existing_items_and_recipes(self):
        d=json.loads(BASE.read_text())
        recipes={r['id']:r for r in d['recipes']}
        self.assertEqual(recipes['stormfern_wrap']['inputs'],{'stormfern_fiber':2})
        self.assertEqual(recipes['reedlock_poultice']['inputs'],{'stormfern_wrap':1,'stormfern_fiber':1})
        self.assertEqual(d['items']['stormfern_wrap']['cmd'],423241)
        self.assertEqual(d['items']['reedlock_poultice']['cmd'],423242)
        for q in (1,2,3):
            spec=fern.item(fern.PROFILES['zapdos'],'material',q)
            self.assertIn(f'realm:2,quality:{q},gather:1b',spec)
            self.assertIn('custom_model_data=423231',spec)
            self.assertIn(f'realm:2,gather:1b,quality:{q}',pred(d,'stormfern_fiber',q))

    def test_rootweave_uses_only_the_existing_shared_bank_and_paid_owner(self):
        nodes,court=fern_test_fixture()
        baseline=fern.build(nodes,court)
        candidate=fern.build(nodes,court,rootweave_bank=True)
        self.assertEqual({k for k in baseline if baseline[k]!=candidate[k]},{'node/bank'})
        self.assertEqual(set(baseline),set(candidate))
        entries=[line for line in candidate['node/bank'].splitlines() if 'attack on attacker' in line]
        self.assertEqual(len(entries),2)
        self.assertIn('if items entity @s weapon.mainhand '+fern.TOOL,entries[0])
        self.assertIn('unless items entity @s weapon.mainhand '+fern.TOOL,entries[1])
        self.assertIn('if function origins_stormlee_herbalist_tier2:held_tier2',entries[1])
        self.assertTrue(all('Health:0.0f' in x and x.endswith(':hit/bank') for x in entries))
        self.assertEqual(sum('data remove entity @s attack' in line for line in candidate['node/bank'].splitlines()),1)
        self.assertIn('#sf_bank owxsf_owner = @s owrh_id',candidate['hit/bank'])
        self.assertIn('#sf_bank owxsf_ready 500',candidate['finish/bank'])
        self.assertIn('scoreboard players remove @s owrh_uses2 1',candidate['wear'])
        altered=deepcopy(nodes)
        altered[2]['host']=(943,71,571)
        with self.assertRaisesRegex(ValueError,'exact reviewed canonical Bank'):
            fern.build(altered,court,rootweave_bank=True)
        with self.assertRaisesRegex(ValueError,'no alias overlay'):
            fern.build(nodes,court,early={'id':'leegrass','pool':'bank'},rootweave_bank=True)

    @unittest.skipUnless(EVIDENCE,'Exact Rushwater evidence root needed')
    def test_exact_source_and_all_witnesses(self):
        nodes,court=fern.bind(Path(EVIDENCE))
        self.assertEqual(tuple((n['id'],n['host'],n['feet']) for n in nodes),fern.ANCHORS)
        self.assertTrue(all(n['steps']>0 for n in nodes))
        f=fern.build(nodes,court)
        for n in nodes:
            k=n['id']
            self.assertIn('minecraft:fern',f['shape/'+k])
            self.assertIn('minecraft:dirt',f['shape/'+k])
            self.assertEqual(f['shape/'+k].count('unless loaded'),2)
            self.assertEqual(f['shape/'+k].count('minecraft:air'),3)
            self.assertIn('owrh_id',f['eligible'])
            self.assertIn('owrh_uses2 matches 1..12',f['hit/'+k])
            self.assertIn('owxsf_ready 500',f['finish/'+k])
        altered=deepcopy(court); altered['anchor']=(673,79,290)
        with self.assertRaises(ValueError):fern.build(nodes,altered)

    @unittest.skipUnless(EVIDENCE,'Exact Rushwater evidence root needed')
    def test_plant_preflights_every_node_and_is_never_automatic(self):
        f=fern.build(*fern.bind(Path(EVIDENCE)))
        self.assertNotIn('plant',f['tick'])
        self.assertNotIn('plant',f['load'])
        place=f['plant/overworld'].splitlines()
        first=next(i for i,l in enumerate(place) if 'setblock' in l)
        self.assertTrue(all('keep' in l for l in place[first:first+6]))
        self.assertEqual(sum('unless loaded' in c for c in place[:first]),6)
        self.assertTrue(any('if entity @a' in c for c in place[:first]))
        self.assertTrue(any('owxsf_gate matches 0' in c for c in place[:first]))
        self.assertEqual(sum('setblock' in c for c in place),6)
        self.assertTrue(all('minecraft:air' in c for c in place[first:first+6]))

    @unittest.skipUnless(EVIDENCE,'Exact Rushwater evidence root needed')
    def test_receipt_and_service_paths_do_not_mint_stock_or_xp(self):
        f=fern.build(*fern.bind(Path(EVIDENCE)))
        for k,_,_ in fern.ANCHORS:
            spend=f['finish/'+k]
            self.assertLess(spend.index('result matches 1'),spend.index('ready 500'))
            self.assertIn('owner = @s owrh_id',spend)
            self.assertIn('distance=..0.79',f['node/'+k])
        for q in (1,2,3):
            out=f['deliver/'+str(q)].splitlines()
            self.assertEqual(len(out),36)
            self.assertTrue(all('unless items entity @s' in x and 'store success' in x for x in out))
        srv=f['service/apply']
        self.assertIn('owxw_r2 matches 4',srv)
        self.assertIn('423241',srv)
        self.assertNotIn('item modify',srv)
        for grade,gain in ((1,8),(2,10),(3,12)):
            with self.subTest(grade=grade):
                expected=fern.wrap(grade)
                self.assertIn(f'{expected} run return run function {fern.NS}:service/grade/{grade}',srv)
                service=f[f'service/grade/{grade}']
                self.assertIn('owxw_r2 matches 4',service)
                self.assertIn(expected,service)
                self.assertEqual(service.count('item modify'),1)
                self.assertLess(service.index(f'owrh_uses2 matches 0..{12-gain}'),service.index('item modify'))
                self.assertLess(service.index('item modify'),service.index(f'owxsf_result matches 1'))
                self.assertLess(service.index('owxsf_result matches 1'),service.index(f'scoreboard players add @s owrh_uses2 {gain}'))
                self.assertNotIn('inventory.',service)
                self.assertNotIn('hotbar.',service)
                self.assertNotIn(' give ',service)
        merged='\n'.join(f.values())
        self.assertNotIn(' give @s minecraft:',merged)
        self.assertNotIn('owzp_xp',merged)
        self.assertNotIn('owsz_xp',merged)


if __name__=='__main__':
    unittest.main()
