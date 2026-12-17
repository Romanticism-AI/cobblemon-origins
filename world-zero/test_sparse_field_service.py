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
