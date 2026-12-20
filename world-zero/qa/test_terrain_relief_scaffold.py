import unittest
from terrain_relief_scaffold import anchor_corrections

class Relief(unittest.TestCase):
    def test_anchor_keeps_exact_median_and_decay_respects_irregular_boundary(self):
        base={(x,0):(70,False,'fir',256) for x in range(5)}
        base[0,3]=(20,True,'water',5)
        z=anchor_corrections(base,{(0,0):100})
        self.assertEqual(z[0,0],30)
        self.assertGreater(z[1,0],z[2,0]);self.assertGreater(z[2,0],z[3,0])
        self.assertEqual(z[0,3],0)
        self.assertEqual(set(z),set(base))
    def test_outside_anchor_refused(self):
        with self.assertRaises(ValueError):anchor_corrections({(0,0):(70,False,'fir',256)},{(1,1):80})

if __name__=='__main__':unittest.main()
