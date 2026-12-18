import unittest

from same_region_patch_separation import disjoint_changes


class SameRegionSeparation(unittest.TestCase):
    def test_separate_chunks_and_columns_do_not_authorize_full_region_replacement(self):
        old=({1:b'old',2:b'old'},{(1,64,0):'tuff'})
        a=({1:b'a',2:b'old'},{**old[1],(3,64,0):'basalt'})
        b=({1:b'old',2:b'b'},{**old[1],(22,65,0):'tuff'})
        d=disjoint_changes(old,a,b)
        self.assertEqual(d['sharedChangedChunks'],0)
        self.assertEqual(d['overlappingChangedColumns'],0)
        self.assertIs(d['safeToReplaceWholeRegionOneAfterOther'],False)
        self.assertIs(d['mergedOrInstalled'],False)

    def test_shared_packet_conflict_even_if_new_voxels_disjoint(self):
        old=({1:b'old'},{(1,64,0):'tuff'})
        a=({1:b'a'},{**old[1],(3,64,0):'basalt'})
        b=({1:b'b'},{**old[1],(7,64,0):'tuff'})
        d=disjoint_changes(old,a,b)
        self.assertEqual(d['sharedChangedChunks'],1)
        self.assertEqual(d['overlappingChangedVoxels'],0)

    def test_refuse_even_one_lost_old_block(self):
        old=({1:b'old'},{(1,64,0):'tuff'})
        with self.assertRaisesRegex(ValueError,'old region'):
            disjoint_changes(old,({1:b'empty'},{}),old)


if __name__=='__main__':
    unittest.main()
