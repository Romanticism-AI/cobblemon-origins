import json
import os
from pathlib import Path
import unittest

from zapdos_field_ledger import LEDGER, NS, build, geometry


def files(p):
    return {name.removeprefix(f'data/{NS}/'): data
            for name,data in p.items() if name.startswith(f'data/{NS}/')}


class ZapdosFieldLedger(unittest.TestCase):
    def test_progression_is_ordered_and_neither_macro_nor_observation_can_repeat(self):
        proof={'habitats':{s['key']:{'pins':[(*s['stand'],'tuff'),(*s['bed'],'tuff'),
                                                   (*s['retreat'],'tuff')],'ray':[]} for s in LEDGER}}
        contents=build(proof)
        f=files(contents)
        for key,start in [('lee',0),('rush',3)]:
            request=f[f'function/spawn/{key}.mcfunction']
            observe=f[f'function/read/{key}.mcfunction']
            leave=f[f'function/withdraw/{key}.mcfunction']
            self.assertIn(f'#phase owzh_state matches {start}',request)
            self.assertLess(request.index('#phase owzh_state -1'),request.index(f':macro/{key}'))
            self.assertIn('if entity @a[distance=..4] run return 0',request)
            self.assertIn('if entity @e[type=cobblemon:pokemon,distance=..8] run return 0',request)
            self.assertIn('unless score #count owzh_state matches 1',request)
            self.assertIn(f'#phase owzh_state {start+1}',request)
            self.assertIn(f'#phase owzh_state matches {start+1}',observe)
            self.assertIn(f'unless predicate {NS}:see_{key}',observe)
            self.assertIn('unless score @s owze_id = #owner owzh_state',observe)
            self.assertIn('distance=..1.4',observe)
            self.assertIn(f'#phase owzh_state {start+2}',observe)
            self.assertIn(f'#phase owzh_state matches {start+2}',leave)
            self.assertIn(f'#phase owzh_state {start+3}',leave)
            pred=json.loads(f[f'predicate/see_{key}.json'])
            self.assertEqual(pred['entity'],'this')
            ray=pred['predicate']['type_specific']['looking_at']
            self.assertEqual(ray['type'],'cobblemon:pokemon')
            self.assertIn(f'Tags:["owzh.{key}_specimen"]',ray['nbt'])
            self.assertIn('Level:2',ray['nbt'])
        self.assertIn('owzp_lv=1..3',f['function/eligible.mcfunction'])
        self.assertIn('owz_realm=2',f['function/eligible.mcfunction'])
        self.assertIn('score #pilot owhr_gate matches 1 run return 0',f['function/operator/arm.mcfunction'])
        self.assertIn('scoreboard players set #armed owzh_state 0',f['function/load.mcfunction'])
        self.assertNotIn('reset * owzh_read',f['function/tick.mcfunction'])
        commands=''.join(f.values())
        for action in ('experience add','give @','scoreboard players set @s owzp_lv','kill @','summon minecraft:'):
            self.assertNotIn(action,commands)
        parser=build(proof,stock=True)
        self.assertNotIn('$spawnpokemon',''.join(parser.values()))
        self.assertFalse(any('/tags/function/' in k for k in parser))
        for s in LEDGER:
            key=s['key']
            inert=files(parser)
            ref=json.loads(inert[f'predicate/see_{key}.json'])
            codec=json.loads(inert[f'advancement/parser_only_{key}.json'])
            self.assertEqual(ref,codec['criteria']['codec']['conditions']['player'][0])

    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_real_two_footprints_los_withdrawals_without_workface_conflict(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        ten=w/'origins-stage33-fixtures/ten-fields/ORIGINS-Ten-Fields-Terrain.zip'
        catalog=w/'origins-canonical-approved-trial/catalog.json'
        p=geometry(ten,catalog)
        self.assertEqual(p['reedglassApproachDryEdges'],2076)
        l,z=[p['habitats'][key] for key in ('lee','rush')]
        for e in (l,z):
            self.assertEqual(len(e['pins']),11)
            self.assertGreater(len(e['ray']),5)
        self.assertEqual((l['withdrawEdges'],z['withdrawEdges']),(7,49))
        self.assertEqual((l['dryEdgesFromStormlee'],z['dryEdgesFromStormlee']),(204,634))
        self.assertEqual(z['nearestExistingWorkFace'],3)
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            geometry(catalog,ten)


if __name__=='__main__':
    unittest.main()
