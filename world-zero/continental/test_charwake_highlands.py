"""Geology controls of the dry Charwake regional study."""
import unittest
import numpy as np

from charwake_highlands import X0,Z0,land,linefield

class CharwakeChecks(unittest.TestCase):
    def test_intersecting_mapped_cross_sections_have_real_mass(self):
        x,z=np.meshgrid(np.arange(-320,-261),np.arange(1720,1781))
        points=((-315,1723,7),(-300,1751,12),(-278,1778,8))
        value,ratio=linefield(x,z,points,16)
        self.assertGreater(value[1751-1720,-300+320],11)
        self.assertEqual(value[1760-1720,0],0)
        self.assertLess(ratio[1751-1720,-300+320],.0001)
        self.assertGreater(np.count_nonzero(value>3),500)

    def test_unfilled_boundary_not_shifted_and_real_natural_grade(self):
        z,x=np.indices((512,512))
        native=np.zeros_like(z,dtype=bool);native[185:465,105:470]=True
        h=np.where(native,112+(z//14),-1024).astype(np.int16)
        m=np.where(native,0,-1).astype(np.int8)
        terrain,caps,moist,rib,cut=land(h,m)
        self.assertTrue(np.all(terrain[~native]==-1024))
        self.assertTrue(np.all(caps[~native]==-1))
        self.assertGreater(np.count_nonzero(terrain[h!=-1024]>h[h!=-1024]),1300)
        self.assertGreater(np.count_nonzero(terrain[h!=-1024]<h[h!=-1024]),300)
        self.assertTrue(np.all(caps[moist]==8))
        self.assertLess(np.count_nonzero(moist),3000)

if __name__=='__main__':unittest.main()
