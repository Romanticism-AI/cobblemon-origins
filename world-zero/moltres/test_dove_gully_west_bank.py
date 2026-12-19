import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dove_gully_west_bank import connected_columns, distance_field, make_bank, tops, trace


class DoveGullyBankTest(unittest.TestCase):
    def test_bank_is_deterministic_connected_and_preserves_old_footprint(self):
        old = {(-1555 + x, z): 91 + (z - 845) // 24 for x in range(6) for z in range(740, 960)}
        candidate = make_bank(old)
        self.assertEqual(candidate, make_bank(dict(reversed(tuple(old.items())))))
        candidate_top = tops(candidate)
        self.assertTrue(connected_columns(candidate_top))
        self.assertFalse(set(old) & set(candidate_top))
        self.assertEqual(len(candidate), 9 * len(candidate_top))
        self.assertGreater(max(candidate_top.values()), max(old.values()) + 22)
        self.assertLess(len(candidate), 160_000)

    def test_missing_existing_bank_is_an_error_not_a_rectangular_fallback(self):
        with self.assertRaisesRegex(ValueError, 'rim absent'):
            make_bank({(-1555, 845): 81})

    def test_ray_reports_unbuilt_crossing_even_if_it_hits_distant_terrain(self):
        terrain = {(3, 98, 0): 'basalt'}
        self.assertEqual(trace(terrain, {(0, 0): 90, (3, 0):98}, (.5,98.62,.5), 0, 0),
                         ((3, 98, 0), 2.5, 2))
        self.assertEqual(trace(terrain, tops(terrain), (.5,98.62,.5), math.pi/2, 0, limit=4)[0], None)

    def test_distance_field_does_not_walk_up_a_two_block_step(self):
        a = {(0,0):0, (1,0):2, (0,1):0, (1,1):1}
        self.assertEqual(distance_field(a,(0,1,0),-10,10)[1,0],3)


if __name__ == '__main__':
    unittest.main()
