"""Voxel fixture for authored entrances and altar interaction space."""
import unittest
from landcraft import altar,cave,mine_entry
from lands import here, DATA

class Geometry(unittest.TestCase):
    def setUp(self):self.vox={}
    def put(self,x,y,z,m):self.vox[x,y,z]=m
    def box(self,x,y,z,X,Y,Z,m):
        for a in range(x,X+1):
            for b in range(y,Y+1):
                for c in range(z,Z+1):self.put(a,b,c,m)
    def free(self,x,y,z):return self.vox.get((x,y,z),'air')=='air'
    def test_caves(self):
        for r in range(3):
            for key,rad in [('den',23),('grotto',27)]:
                self.vox.clear()
                cave(r,key,self.put,self.box)
                for u,v in ((0,0),(0,rad-4),(rad-4,0),(-rad+4,0),(0,-rad+4)):
                    x,y,z=here(r,key,u,v)
                    self.assertTrue(all(self.free(x,y+k,z) for k in range(1,4)),(r,key,u,v))
                for d in DATA:
                    if d['r']!=r or d['site']!=key or d['kind']=='site':continue
                    x,y,z=d['pos']
                    self.assertTrue(all(self.free(x,y+k,z) for k in range(1,4)),(r,key,d))
                x,y,z=here(r,key)
                self.assertTrue(any(not self.free(x,y+k,z) for k in range(7,20)))
    def test_mine_and_altar(self):
        for r in range(3):
            self.vox.clear()
            mine_entry(r,self.put,self.box)
            for v in range(1,10):
                x,y,z=here(r,'mine',0,v)
                self.assertTrue(all(self.free(x,y+k,z) for k in range(1,6)))
            self.vox.clear()
            markers=[]
            altar(r,self.put,self.box,lambda *a:markers.append(a),lambda *a:None)
            self.assertEqual(len(markers),1)
            for v in range(0,16):
                x,y,z=here(r,'altar',0,v)
                self.assertTrue(all(self.free(x,y+k,z) for k in range(1,3)))
if __name__=='__main__':unittest.main()
