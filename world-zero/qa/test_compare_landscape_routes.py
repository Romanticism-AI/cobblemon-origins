import unittest
from compare_landscape_routes import feet_masks,distances,OFF

def bit(*ys):return sum(1<<(y+OFF) for y in ys)

class Routes(unittest.TestCase):
    def test_step_and_reciprocal_drop(self):
        blocks={(0,0):bit(64),(1,0):bit(64,65),(2,0):bit(64,65)}
        feet=feet_masks(blocks)
        a=(0,65,0);b=(2,66,0)
        self.assertEqual(distances(blocks,feet,a,{b})[0][b],2)
        self.assertEqual(distances(blocks,feet,b,{a})[0][a],2)
    def test_overhead_blocks_step_and_drop(self):
        blocks={(0,0):bit(64,67),(1,0):bit(64,65)}
        feet=feet_masks(blocks)
        a=(0,65,0);b=(1,66,0)
        with self.assertRaises(ValueError):distances(blocks,feet,a,{b})
        with self.assertRaises(ValueError):distances(blocks,feet,b,{a})

if __name__=='__main__':unittest.main()
