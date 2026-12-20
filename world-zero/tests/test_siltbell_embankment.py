from pathlib import Path
import sys
import unittest

WORLD = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORLD), str(WORLD/'continental')]

from moraine_seam import cross
from reedglass_approach import build_terrain
from zapdos.siltbell_embankment import BENCH, KNOTS, WEST, build, in_view


class SiltbellTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dry, water, new, _, _ = build_terrain()
        cls.prior = dry|water|new
        cls.added, cls.proof = build(cls.prior)

    def test_real_macro_circuit_does_not_replace_freight_or_flood_a_cell(self):
        self.assertFalse({p[::2] for p in self.added} & {p[::2] for p in self.prior})
        self.assertNotIn('water', self.added.values())
        p = self.proof
        self.assertEqual((p['trace_steps'],p['west_to_landmark_dry_steps'],p['east_to_landmark_dry_steps']),
                         (147,79,60))
        self.assertEqual(p['unchanged_freight_comparisons'],49)
        self.assertEqual(p['new_columns'],2840)
        self.assertGreater(p['reachable_new_columns']/p['new_columns'],.98)
        self.assertFalse(p['activated'])

    def test_witness_is_in_the_world_not_just_in_receipt(self):
        both=self.prior|self.added
        pts=self.proof['visible_landmark_witnesses']
        self.assertEqual(pts[-1][0],BENCH)
        for feet,target in pts:
            self.assertEqual(both[target],'copper_block')
            self.assertFalse(in_view(self.prior,feet,target))
            self.assertTrue(in_view(both,feet,target))

    def test_rejects_missing_contact(self):
        x,y,z=WEST
        bad=dict(self.prior)
        del bad[x,y-1,z]
        with self.assertRaisesRegex(ValueError,'Expected dry freight'):
            build(bad)

    def test_rejects_claimed_trace_even_if_older_block_is_deep(self):
        x,z=next(p for p in cross(KNOTS) if p != WEST[::2])
        with self.assertRaisesRegex(ValueError,'Old footprint obstructs'):
            build(self.prior|{(x,22,z):'basalt'})


if __name__ == '__main__':
    unittest.main()
