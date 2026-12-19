from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from whiteout_threshold_masonry import FACES, furnish, stance_graph


class ThresholdTest(unittest.TestCase):
    def test_remapping_is_only_the_exact_occupied_faces(self):
        original={p:m for p,(m,_) in FACES.items()}|{(1,2,3):'stone'}
        candidate=furnish(original)
        self.assertEqual(candidate.keys(),original.keys())
        self.assertEqual({p for p in original if original[p]!=candidate[p]},FACES.keys())
        self.assertEqual(stance_graph(original),stance_graph(candidate))

    def test_unknown_or_no_longer_occupied_face_is_not_rewritten(self):
        original={p:m for p,(m,_) in FACES.items()}
        p=next(iter(original))
        with self.assertRaisesRegex(ValueError,'material drift'):
            furnish(original|{p:'stone'})
        del original[p]
        with self.assertRaisesRegex(ValueError,'missing original'):
            furnish(original)
