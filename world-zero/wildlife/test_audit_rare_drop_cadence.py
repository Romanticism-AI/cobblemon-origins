from pathlib import Path
import os
import unittest

from audit_rare_drop_cadence import cadence, audit


class CadenceTest(unittest.TestCase):
    def test_tenth_is_not_a_guarantee_at_ten_percent(self):
        row=cadence(10)
        self.assertEqual(row['meanVictoriesToFirst'],10)
        self.assertEqual(row['victoriesForAtLeastHalfChance'],7)
        self.assertEqual(row['victoriesForAtLeastNinetyPercentChance'],22)
        self.assertEqual(row['noRareAfter10VictoriesPercent'],34.87)

    def test_missing_and_invented_rates_are_not_coerced(self):
        for bad in (0,100,True,None,'5',-1):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                cadence(bad)
        with self.assertRaisesRegex(ValueError,'unreviewed'):
            audit(b'{}')

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_CATALOG'),'requires the pinned catalog')
    def test_all_rows_are_accounted_for_without_inventing_any(self):
        result=audit(Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes())
        self.assertEqual(result['rareProposalsWithRates'],77)
        self.assertEqual(len(result['familiesWithoutReviewedRates']),13)
        self.assertEqual(len({r['family'] for r in result['records'] + result['familiesWithoutReviewedRates']}),90)
        self.assertFalse(result['grantedLoot'])
        self.assertFalse(result['rngOrPityRulesChanged'])
        self.assertTrue(all(row['meanRareUnitsPer100Victories']<row['meanCommonUnitsPer100Victories'] for row in result['records']))


if __name__ == '__main__':
    unittest.main()
