import json
import os
from pathlib import Path
import unittest

from sparse_field_service import build
from sparse_harvest_runtime import audited, build as harvest

SOURCE = os.getenv('ORIGINS_SEAM_PROOFS')


class FieldServiceTests(unittest.TestCase):
    def test_normal_pack_is_inert(self):
        self.assertEqual(build()['tick'], 'return 0\n')
        self.assertEqual(set(build()), {'load','tick'})

    def test_exact_tool_living_request_and_grade_menu(self):
        rows = [
            {'realm': realm, 'stage': 'off_private_sparse_proof', 'switches': {'economy': False},
             'stand_feet': (i * 32, 70, 1), 'host': (i * 32 + 1, 70, 1),
             'job_id': f'test_{realm}', 'host_block': 'minecraft:stone',
             'standing_support': 'minecraft:tuff', 'id': f'{realm}_test', 'label': 'Test material'}
            for i, realm in enumerate(('zapdos', 'moltres'))
        ]
        f = build(rows)
        for realm, tool_model, wear in [('zapdos', 423230, 'owrh_uses2'), ('moltres', 423232, 'owrh_uses3')]:
            tick = next(line for line in f['tick'].splitlines() if line.endswith(':face/' + realm))
            self.assertIn('nbt={DeathTime:0s,OnGround:1b}', tick)
            self.assertIn('unless entity @s[nbt={Health:0.0f}]', tick)
            self.assertIn('if score @s owxf_service matches 1..', tick)
            prompt = next(line for line in f['tick'].splitlines()
                          if f'#{realm} owxf_gate matches 1' in line
                          and line.endswith('run scoreboard players enable @s owxf_service'))
            self.assertEqual(tick.split(' if score @s owxf_service',1)[0],
                             prompt.rsplit(' run scoreboard',1)[0])
            menu = json.loads(f['menu/' + realm].removeprefix('tellraw @s '))
            self.assertIn({'score': {'name': '@s', 'objective': wear}}, menu)
            self.assertEqual([part['clickEvent']['value'] for part in menu if 'clickEvent' in part],
                             [f'/trigger owxf_service set {q}' for q in (1, 2, 3)])
            for q in (1, 2, 3):
                repair = f[f'repair/{realm}/{q}'].splitlines()
                self.assertIn(f'custom_model_data={tool_model}', repair[0])
                self.assertIn('weapon.mainhand', repair[0])
                self.assertIn(f'quality:{q}', repair[3])
                self.assertIn('owxf_paid matches 1', repair[4])
                self.assertEqual(repair[5], f'scoreboard players add @s {wear} {q + 1}')
        # Purge offline holders too, before a new physical eligibility pass.
        loop = f['tick'].splitlines()
        self.assertEqual(loop[2], 'scoreboard players reset * owxf_service')
        self.assertTrue(all(':face/' in x for x in loop[:2]))
        self.assertTrue(all(x.endswith('scoreboard players enable @s owxf_service') for x in loop[3:]))
        self.assertIn('scoreboard players reset * owxf_service', f['load'])
        with self.assertRaisesRegex(ValueError, 'More than one field-service stance'):
            build(rows + [rows[0]])

    @unittest.skipUnless(SOURCE, 'Need exact private proof folder')
    def test_debit_matches_producer_and_only_then_repairs_independently(self):
        rows = audited(Path(SOURCE))
        f, producer = build(rows), harvest(rows)
        for realm, r, job, source, model, stance in (
            ('zapdos', 2, 'lockbank_seam', 'lockbank_silt_clay', 423250, '1398.5 67 318.5'),
            ('moltres', 3, 'redwash_seam', 'redwash_calcite', 423251, '-1324.5 109 584.5'),
        ):
            self.assertIn(f'positioned {stance}', f['tick'])
            self.assertIn(f'#{job} owzs_stage matches 2', f['tick'])
            self.assertIn(f'#{realm} owxf_gate matches 1', f['tick'])
            self.assertIn(f'owz_realm={r}', f['tick'])
            for q in (1, 2, 3):
                recipe = f[f'repair/{realm}/{q}']
                identity = f'source:"{source}",realm:{r},tier:{r-1},quality:{q}'
                self.assertIn(f'custom_model_data={model}', recipe)
                self.assertIn(identity, recipe)
                self.assertIn(identity, producer['pay/'+realm])
                self.assertLess(recipe.index(f'owrh_uses{r} matches 0..{11-q}'), recipe.index('clear @s'))
                self.assertEqual(recipe.count('clear @s'), 1)
                self.assertIn(f'}}}}] 1\n', recipe)
                self.assertLess(recipe.index('owxf_paid matches 1'), recipe.index(f'add @s owrh_uses{r} {q+1}'))
                self.assertNotIn('score #', recipe)  # no shared purchase state
                self.assertNotIn('give ', recipe)
                self.assertNotIn('setblock ', recipe)

    @unittest.skipUnless(SOURCE, 'Need exact private proof folder')
    def test_refuses_binding_pre_enabled(self):
        rows = audited(Path(SOURCE))
        rows[0]['switches']['economy'] = True
        with self.assertRaises(ValueError):
            build(rows)


if __name__ == '__main__':
    unittest.main()
