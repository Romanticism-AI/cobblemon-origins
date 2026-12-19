from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from dove_gully_return_trail import design, visible


class GullyTrailTest(unittest.TestCase):
    def test_flat_return_chain_has_visible_sparse_flush_stones(self):
        road=[(x,1,0) for x in range(95)]
        blocks={(x,0,0):'terracotta' for x in range(95)}
        changes, markers=design(blocks,road)
        self.assertEqual((markers[0],markers[-1]),(0,94))
        self.assertTrue(all(0<b-a<=8 for a,b in zip(markers,markers[1:])))
        self.assertEqual(changes.keys(),{(i,0,0) for i in markers})

    def test_vertical_obstacle_blocks_the_target_stone(self):
        self.assertFalse(visible({(2,1,0):'basalt'},(0,0,0),(4,-1,0)))

    def test_path_with_missing_support_is_rejected(self):
        road=[(x,1,0) for x in range(95)]
        blocks={(x,0,0):'terracotta' for x in range(95) if x!=15}
        with self.assertRaisesRegex(ValueError,'dry floor'):
            design(blocks,road)


if __name__=='__main__':
    unittest.main()
