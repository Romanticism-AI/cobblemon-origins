from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from thunderhead_return_cairn import BAND, STACKS, sculpture


class ThunderheadCairnTest(unittest.TestCase):
    def setUp(self):
        self.stable={(x,y,z):m for (x,z),(y,m,_) in STACKS.items()}

    def test_marker_is_supported_and_additive(self):
        new=sculpture(self.stable)
        self.assertEqual(len(new),10)
        self.assertFalse(new.keys() & self.stable.keys())
        self.assertEqual(new[BAND],'yellow_terracotta')
        self.assertTrue(all((x,y-1,z) in new or (x,y-1,z) in self.stable for x,y,z in new))

    def test_inexact_support_or_obstructed_marker_is_rejected(self):
        point=next(iter(self.stable))
        with self.assertRaisesRegex(ValueError,'exact original'):
            sculpture(self.stable|{point:'stone'})
        with self.assertRaisesRegex(ValueError,'replaces old'):
            sculpture(self.stable|{BAND:'stone'})
