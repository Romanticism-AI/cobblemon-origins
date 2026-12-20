from collections import Counter
import unittest
import numpy as np
from zapdos_ecological_surface import (material_field,NODATA,SHAPE,area,encode,chunk_nbt,rebuild_region,write_region,
    native_decode,records,payload)

class Ecology(unittest.TestCase):
    def test_same_height_field_different_runoff_and_repeatability(self):
        z,x=np.indices((128,128))
        # Dry trough, gentle broad floor and narrow convex ridge.
        h=99+np.round(19*np.exp(-((x-83)/14)**2)-10*np.exp(-((x-42)/14)**2)
                      +.12*(z-60)+2*np.sin(z/7)).astype(np.int16)
        h[:10]=NODATA
        before=h.copy()
        a,(_,_,slope,_,_,draw,_)=material_field(h)
        b,_=material_field(h)
        self.assertTrue(np.array_equal(a,b) and np.array_equal(h,before))
        self.assertTrue(np.all(a[:10]==0) and len(np.unique(a[20:]))>=3)
        self.assertGreater(float(np.max(slope)),.45)
        self.assertLess(float(np.min(draw[20:])),1.0)

    def test_caps_only_and_nontarget_packet_protection(self):
        cx,cz=132,-79;rx,rz=cx//32,cz//32;i=cx%32+32*(cz%32)
        initial={(4,y,3):'minecraft:andesite' for y in range(74,88)}
        packet=encode(chunk_nbt(cx,cz,initial))
        extra={(4,y,3):'minecraft:andesite' for y in range(75,89)}
        altered=encode(chunk_nbt(cx+1,cz,extra))
        pristine=encode(chunk_nbt(cx+2,cz,extra))
        current={i:packet,i+1:altered,i+2:pristine}
        old_zip=rebuild_region(bytes(8192),current)
        row=(rx,rz,{i+2:pristine},{i:packet,i+1:pristine,i+2:pristine},current,{i,i+1})
        h=np.full(SHAPE,NODATA,dtype=np.int16);m=np.zeros(SHAPE,dtype=np.uint8)
        a,b=area(cx,cz);h[a+3,b+4]=87;m[a+3,b+4]=2
        result,changes,seam,chunks=write_region(old_zip,row,h,m)
        q=records(result)
        self.assertEqual((changes,seam,chunks),(Counter({'andesite→moss_block':1}),1,1))
        self.assertEqual(q[i+1],altered);self.assertEqual(q[i+2],pristine)
        after=native_decode(payload(q[i]),cx,cz)
        self.assertEqual(after,initial|{(4,87,3):'minecraft:moss_block'})

if __name__=='__main__':unittest.main()
