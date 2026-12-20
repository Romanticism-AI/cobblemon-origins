import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from canonical_drop_tables import compile_tables
import propose_early_drop_tables as early


class EarlyDropProposals(unittest.TestCase):
    def test_fake_catalog_cannot_substitute_proposals(self):
        with self.assertRaisesRegex(ValueError,'unreviewed Stage II source'):
            early.proposal(b'{}')

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_CATALOG'),'exact approved Stage II catalog required')
    def test_exact_catalog_missing_rows_only(self):
        raw=Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes()
        original=compile_tables(raw)
        out=early.proposal(raw)
        self.assertEqual(out['canonical_tables_unchanged'],77)
        self.assertEqual(out['new_proposed_rows'],13)
        self.assertEqual(out,early.proposal(raw))
        self.assertFalse(out['native_grants_enabled'])
        self.assertFalse(out['native_ids_assigned'])
        self.assertFalse(out['native_eligibility_measured'])
        self.assertFalse(out['progression_requires_rare'])
        self.assertEqual({p.family for p in original.values() if not p.drops},{r['family'] for r in out['rows']})
        pidgey=out['rows'][3]['drops']
        self.assertEqual((pidgey[0]['name'],pidgey[0]['category']),('Amber Plumage','common_shared'))
        self.assertEqual((pidgey[1]['name'],pidgey[1]['name_basis']),('Colored Feather','approved name'))
        self.assertEqual(out['rows'][7]['drops'][0]['name'],'Glacial Shard')
        self.assertTrue(all(r['first_rare_by_eligible_victories']['victoriesForAtLeastNinetyPercentChance'] in (38,45)
                            for r in out['rows']))
        self.assertNotIn('Dawn Quill',json.dumps(out['rows'][3]['drops']))

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_CATALOG'),'exact approved Stage II catalog required')
    def test_shared_material_reclassification_or_alias_conflict_rejected(self):
        raw=Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes()
        f001=early.ROWS[0]
        bad=list(f001)
        bad[5]='Amber Plumage'
        with patch.object(early,'ROWS',(tuple(bad),*early.ROWS[1:])):
            with self.assertRaisesRegex(ValueError,'collides'):
                early.proposal(raw)
        bad=list(f001)
        bad[2]='rock fragment'
        with patch.object(early,'ROWS',(tuple(bad),*early.ROWS[1:])):
            with self.assertRaisesRegex(ValueError,'exact catalog category and spelling'):
                early.proposal(raw)


if __name__=='__main__':
    unittest.main()
