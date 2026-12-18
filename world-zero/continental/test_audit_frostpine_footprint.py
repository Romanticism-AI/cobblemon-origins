import unittest
from audit_frostpine_footprint import new_columns


class DeltaTest(unittest.TestCase):
    def test_exact_owner_counts_once_and_supports_negative_coordinates(self):
        claims = {(-1,-1):{'articuno':(0,)*15+(1<<15,)}}
        self.assertEqual(new_columns({(1,1)}, {(1,1),(-1,-1)}, claims), {'articuno':1})

    def test_reject_foreign_unreserved_or_removed_columns(self):
        with self.assertRaisesRegex(ValueError,'removed'):
            new_columns({(7,7)},set(),{})
        for claims in ({}, {(0,0):{'zapdos':(1,)+(0,)*15}}):
            with self.subTest(claims=claims), self.assertRaisesRegex(ValueError,'outside'):
                new_columns(set(),{(0,0)},claims)


if __name__ == '__main__':
    unittest.main()
