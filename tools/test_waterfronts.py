"""Every relocated waterfront has actual water, a dry casting edge and unique geometry."""
import unittest
import numpy as np
from lands import WET, DATA, here, wet_here, region
from waterfronts import shore_plan, coords
class Water(unittest.TestCase):
    def test_shores(self):
        shapes=[]
        for r in range(3):
            for k in WET:
                x,y,z=here(r,k)
                zz,xx=np.mgrid[z-100:z+101,x-100:x+101]
                wet,bed,walk,_,_=shore_plan(r,k,xx,zz,np.zeros_like(xx))
                self.assertGreater(wet.sum(),400,(r,k))
                self.assertFalse((walk&wet).any())
                self.assertTrue(walk[100,100],(r,k))
                for d in DATA:
                    if d['r']!=r or d['site']!=k:continue
                    a,h,b=d['pos'];u,v=a-x+100,b-z+100
                    self.assertEqual(region(a,b),r)
                    if d.get('id',0)>=9:
                        self.assertTrue(wet[v,u],d)
                        self.assertLess(bed[v,u],69)
                        self.assertTrue(walk[v-2:v+3,u-2:u+3].any(),d)
                    else:self.assertFalse(wet[v,u],d)
                shapes.append(wet.tobytes())
        self.assertEqual(len(set(shapes)),18)
if __name__=='__main__':unittest.main()
