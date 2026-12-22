"""Reference-equivalent vectorized native codec tests; offline only."""
import sys,unittest
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','platform','qa','economy','wildlife/renewable_population')]
from macro_bulk_native_codec import empty_chunk_nbt,scalar_cells,pack_array
from offline_anvil import chunk_nbt,parse_chunk,padded_words,tag_array
class TestMacroBulkNativeCodec(unittest.TestCase):
    def test_words(self):
        R=np.random.default_rng(33)
        for bits in (4,5,6,7,9,12):
            for n in (1,64,255,256,4096):
                a=R.integers(0,1<<bits,size=n,dtype=np.uint16);self.assertEqual(pack_array(a,bits),tag_array(padded_words(list(map(int,a)),bits)))
    def test_native_reference(self):
        R=np.random.default_rng(20261222)
        for i in range(20):
            top=R.integers(45,145,(16,16),dtype=np.int16);bottom=top-R.integers(10,22,(16,16),dtype=np.int16)
            if i%3==0:top[R.random((16,16))<.36]=-999;bottom[top==-999]=-999
            if i%4==0:top[:]=95;bottom[:]=64
            cap,sub,core=(R.integers(1,16,(16,16),dtype=np.uint8) for _ in range(3));cells=scalar_cells(top,bottom,cap,sub,core);v=empty_chunk_nbt(-80+i,20,top,bottom,cap,sub,core);self.assertEqual(v,chunk_nbt(-80+i,20,cells));self.assertEqual(parse_chunk(v,-80+i,20,extra_dry={'moss_block'}),cells)
    def test_empty_refused(self):
        t=np.full((16,16),-999,np.int16);a=np.ones((16,16),np.uint8)
        with self.assertRaises(ValueError):empty_chunk_nbt(0,0,t,t,a,a,a)
if __name__=='__main__':unittest.main()
