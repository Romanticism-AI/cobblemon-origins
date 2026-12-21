"""Regression: normalized source materials must not hide native palette loss."""
import unittest
from verify_leegrass_final_meadow import raw_states
from leegrass_final_meadow import encode,native_decode
from offline_anvil import chunk_nbt

class LeegrassNativeNames(unittest.TestCase):
    def test_exact_raw_entry_and_properties(self):
        cells={(7,71,4):'minecraft:stone',(8,73,4):'minecraft:spruce_leaves'}
        packet=encode(chunk_nbt(32,0,cells,persistent_spruce=True,wetland_plants=True))
        self.assertEqual(native_decode(0,packet),cells)
        self.assertEqual(raw_states(packet)[7,71,4],{'Name':'minecraft:stone'})
        self.assertEqual(raw_states(packet)[8,73,4],{'Name':'minecraft:spruce_leaves','Properties':{'distance':'7','persistent':'true','waterlogged':'false'}})

    def test_reject_old_unnamespaced_writer(self):
        packet=encode(chunk_nbt(32,0,{(7,71,4):'stone'},persistent_spruce=True,wetland_plants=True))
        with self.assertRaises(ValueError):native_decode(0,packet)
        with self.assertRaises(ValueError):raw_states(packet)

if __name__=='__main__':unittest.main()
