from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from stormlee_first_bank import LIMITS, terrain, tops, connected_columns


class FirstBankTest(unittest.TestCase):
    def test_curved_bank_has_decreasing_supported_slope_not_plateau(self):
        z0,z1=LIMITS
        rim={z:(700,81) for z in range(z0-2,z1+3)}
        occupied={(700,z):81 for z in rim}
        mask={(x,z):(65535,)*16 for x in range(40,45) for z in range(20,28)}
        with patch('stormlee_first_bank.seam',return_value=(occupied,rim)):
            b,_=terrain({},mask)
        cols=tops(b)
        self.assertTrue(connected_columns(cols))
        self.assertFalse(occupied.keys()&cols.keys())
        z=(z0+z1)//2
        self.assertGreater(cols[699,z],cols[680,z])
        self.assertEqual(len(b),8*len(cols))

    def test_mask_denial_cannot_make_a_detached_extension(self):
        z0,z1=LIMITS
        rim={z:(700,81) for z in range(z0-2,z1+3)}
        with patch('stormlee_first_bank.seam',return_value=({(700,z):81 for z in rim},rim)):
            with self.assertRaisesRegex(ValueError,'continuous bounded landform'):
                terrain({}, {})
