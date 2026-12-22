"""Source-water scope controls; does not require a native server/archive."""
import unittest,sys
from pathlib import Path
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'platform'),str(WORLD/'continental')]
from offline_anvil import chunk_nbt,parse_chunk,RIMEWOOD_POOL_SOURCES,MELTWATER_SOURCES

class Scope(unittest.TestCase):
 def encode(self,p,**kwargs):
    x,y,z=p;cx,cz=x//16,z//16;q=(x%16,y,z%16)
    return chunk_nbt(cx,cz,{q:'minecraft:water'},**kwargs),cx,cz,q
 def test_independent_scopes(self):
    self.assertEqual(len(RIMEWOOD_POOL_SOURCES),108)
    self.assertEqual(len(MELTWATER_SOURCES),5)
    self.assertFalse(RIMEWOOD_POOL_SOURCES&MELTWATER_SOURCES)
    one=sorted(RIMEWOOD_POOL_SOURCES)[0];fishing=sorted(MELTWATER_SOURCES)[0]
    tests=((one,{'rimewood_pool_sources':True},{'meltwater_sources':True}),
           (fishing,{'meltwater_sources':True},{'rimewood_pool_sources':True}))
    for p,right,wrong in tests:
        raw,cx,cz,q=self.encode(p,**right)
        self.assertEqual(parse_chunk(raw,cx,cz,**right),{q:'minecraft:water'})
        self.assertEqual(raw,self.encode(p,**right,**wrong)[0]) # old option does not change encoding
        for k in ({},wrong):
            with self.assertRaises(ValueError):self.encode(p,**k)
            with self.assertRaises(ValueError):parse_chunk(raw,cx,cz,**k)
 def test_wrong_depth_and_contour(self):
    for p in ((-1671,93,-1528),(-1671,96,-1528),(-1680,95,-1528),(-1675,95,-1531),(-1289,104,-441),(0,65,0)):
        for flags in ({'rimewood_pool_sources':True},{'meltwater_sources':True,'rimewood_pool_sources':True}):
            with self.assertRaises(ValueError):self.encode(p,**flags)
 def test_flowing_water_rejected(self):
    raw,cx,cz,q=self.encode((-1671,95,-1528),rimewood_pool_sources=True)
    marker=b'level\x00\x010';self.assertEqual(raw.count(marker),1)
    with self.assertRaises(ValueError):parse_chunk(raw.replace(marker,b'level\x00\x011'),cx,cz,rimewood_pool_sources=True)
 def test_dry_unchanged(self):
    cells={(3,72,3):'minecraft:stone'}
    old=chunk_nbt(0,0,cells)
    self.assertEqual(parse_chunk(old,0,0),cells)
    self.assertEqual(parse_chunk(old,0,0,rimewood_pool_sources=True),cells)
if __name__=='__main__':unittest.main()
