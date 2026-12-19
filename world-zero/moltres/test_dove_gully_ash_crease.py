from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dove_gully_native_join import plan
from dove_gully_ash_crease import CENTRE, habitat


class AshCreaseCandidateTest(unittest.TestCase):
    def test_degenerate_narrow_shelf_does_not_become_a_hunt(self):
        x,y,z=CENTRE
        with self.assertRaisesRegex(ValueError,'25 new'):
            habitat({(x,y-1,z):'tuff'},{})

    def test_square_pad_without_contiguous_visual_context_is_rejected(self):
        x,y,z=CENTRE
        ground={(x+i,y-1,z+j):'tuff' for i in range(-2,3) for j in range(-2,3)}
        with self.assertRaisesRegex(ValueError,'contiguous landform'):
            habitat(ground,{})

    def test_only_the_two_exact_hosts_may_be_used_for_native_plan(self):
        with self.assertRaisesRegex(ValueError,'unknown exact host scope'):
            plan(None,None,None,expected_host='unreviewed')
