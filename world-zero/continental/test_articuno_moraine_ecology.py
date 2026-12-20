"""Terrain-aware canopy and inherited protection controls."""
import unittest

import numpy as np

from articuno_moraine_ecology import X0,Z0,STANDS,H0,eco,grow,noise,prng

class WhiteoutEcotones(unittest.TestCase):
    def test_coherent_noise_is_stable_for_native_array_coordinates(self):
        for x,z in ((-1522,-2112),(-1319,-2401),(-1430,-2300)):
            self.assertEqual(noise(np.int64(x),np.int64(z),7),noise(x,z,7))
            self.assertLess(abs(noise(x,z,17)-noise(x+1,z,17)),.15)
            self.assertGreaterEqual(prng(x,z,3),0)
            self.assertLess(prng(x,z,3),1)

    def test_fir_roots_protected_and_palette_stays_off_inherited_strip(self):
        x,z,*_=STANDS[4]
        a,b=x-X0,z-Z0
        h=np.full((512,512),H0,dtype=np.int16)
        materials=np.full_like(h,-1)
        h[b-26:b+26,a-45:a+40]=89
        materials[b-26:b+26,a-45:a+40]=0
        materials[b-26:b+26,a-3:a+3]=-1
        cap,allowed,forest,_,_=eco(h,materials)
        self.assertTrue(np.all(cap[:,a-3:a+3]==-1))
        self.assertFalse(np.any(allowed[:,a-11:a+11]))
        voxels,roots=grow(h,cap,allowed,forest)
        self.assertGreater(len(roots),1)
        for xyz in roots:
            self.assertEqual(voxels[xyz],'minecraft:spruce_log')
            X,Y,Z=xyz
            self.assertEqual(h[Z-Z0,X-X0]+1,Y)
        self.assertFalse(any(a-3<=X-X0<a+3 for X,Y,Z in voxels))

if __name__=='__main__':
    unittest.main()
