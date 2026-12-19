from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dove_gully_ash_shelter import CUT, LIP, connected_hang, sculpt


class AshShelterTest(unittest.TestCase):
    def test_lip_must_have_cardinal_attachment(self):
        source={(1,1,1):'basalt'}
        self.assertFalse(connected_hang(source,{(2,2,1):'basalt'}))
        self.assertTrue(connected_hang(source,{(2,1,1):'basalt',(2,2,1):'basalt'}))

    def test_cut_never_uses_own_new_floor_as_proof(self):
        with self.assertRaisesRegex(ValueError,'inherited supporting bank'):
            sculpt({})

    def test_roof_and_cut_do_not_claim_any_ash_floor_column(self):
        self.assertTrue(all(x<=-1621 for x in CUT.keys()|LIP.keys()))
        self.assertTrue(all(high>=84 for _,_,high in CUT.values()))
