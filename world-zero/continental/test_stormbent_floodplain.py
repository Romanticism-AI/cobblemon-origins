"""Dry channel and riparian rooting controls for Stormbent."""
import unittest
import numpy as np

from stormbent_floodplain import TRUNK,BRANCH,X0,Z0,fit,shaping,ecology

class StormbentChecks(unittest.TestCase):
    def test_mapped_downhill_confluence(self):
        x,*_=fit(-1255,TRUNK)
        self.assertEqual(x,fit(-1255,BRANCH)[0])
        self.assertIsNone(fit(-1451,TRUNK))
        self.assertIsNone(fit(-1300,BRANCH))

    def test_dry_banks_and_inside_channel_different_grades(self):
        z,x=np.indices((512,512));valid=(z>57)&(z<477)&(x>250)&(x<511)
        base=np.where(valid,111+z//11,-1024).astype(np.int16)
        materials=np.where(valid,0,-1).astype(np.int8)
        h,c,soil,st,near=shaping(base,materials)
        self.assertGreater(np.count_nonzero(h<base),5000)
        self.assertGreater(np.count_nonzero(h>base),750)
        self.assertTrue(np.all(h[~valid]==-1024))
        self.assertTrue(np.all(c[~valid]==-1))
        self.assertTrue(np.all(c[soil]==2))
        plants,trees,reeds=ecology(h,c,soil,st,near)
        self.assertGreater(len(trees),12)
        self.assertGreater(reeds,20)
        self.assertTrue(all(plants[k]=='minecraft:spruce_log' for k in trees))
        self.assertTrue(all(y>h[z-Z0,x-X0] for x,y,z in plants))

if __name__=='__main__':unittest.main()
