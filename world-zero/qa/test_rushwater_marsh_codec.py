import unittest,sys
from pathlib import Path
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/'platform')]
from offline_anvil import chunk_nbt,parse_chunk,RUSHWATER_MARSH_SOURCES,RUSHWATER_FALLEN_LOGS,RUSHWATER_LOG_X,RIMEWOOD_POOL_SOURCES,MELTWATER_SOURCES
class Scope(unittest.TestCase):
 def fixture(self,pos,kind,**kw):
    x,y,z=pos;cx,cz=x//16,z//16;q=x%16,y,z%16
    return chunk_nbt(cx,cz,{q:kind},**kw),cx,cz,q
 def test_three_separate_water_scopes(self):
    self.assertEqual(len(RUSHWATER_MARSH_SOURCES),115)
    self.assertFalse(RUSHWATER_MARSH_SOURCES&(RIMEWOOD_POOL_SOURCES|MELTWATER_SOURCES))
    for scope,each in (('rushwater_marsh_sources',RUSHWATER_MARSH_SOURCES),('rimewood_pool_sources',RIMEWOOD_POOL_SOURCES),('meltwater_sources',MELTWATER_SOURCES)):
        for p in (min(each),max(each)):
            raw,cx,cz,q=self.fixture(p,'minecraft:water',**{scope:True})
            self.assertEqual(parse_chunk(raw,cx,cz,**{scope:True}),{q:'minecraft:water'})
            wrong={k:True for k in ('rushwater_marsh_sources','rimewood_pool_sources','meltwater_sources') if k!=scope}
            with self.assertRaises(ValueError):parse_chunk(raw,cx,cz,**wrong)
            with self.assertRaises(ValueError):self.fixture(p,'minecraft:water',**wrong)
 def test_wrong_marsh_depth_or_placement(self):
    for p in ((925,65,557),(925,68,557),(918,66,555),(931,66,557),(940,67,569)):
        with self.assertRaises(ValueError):self.fixture(p,'minecraft:water',rushwater_marsh_sources=True)
 def test_exact_horizontal_state(self):
    self.assertEqual(len(RUSHWATER_FALLEN_LOGS),4)
    for p in sorted(RUSHWATER_FALLEN_LOGS):
        raw,cx,cz,q=self.fixture(p,RUSHWATER_LOG_X,rushwater_marsh_sources=True,persistent_spruce=True)
        self.assertEqual(parse_chunk(raw,cx,cz,rushwater_marsh_sources=True,persistent_spruce=True),{q:RUSHWATER_LOG_X})
        with self.assertRaises(ValueError):parse_chunk(raw,cx,cz,persistent_spruce=True)
        with self.assertRaises(ValueError):self.fixture(p,RUSHWATER_LOG_X)
        marker=b'axis\x00\x01x';self.assertEqual(raw.count(marker),1)
        with self.assertRaises(ValueError):parse_chunk(raw.replace(marker,b'axis\x00\x01z'),cx,cz,rushwater_marsh_sources=True,persistent_spruce=True)
    for p in ((913,69,553),(914,68,553),(918,69,553),(914,69,554)):
        with self.assertRaises(ValueError):self.fixture(p,RUSHWATER_LOG_X,rushwater_marsh_sources=True,persistent_spruce=True)
 def test_default_vertical_log_unchanged(self):
    p=(914,69,553);kw=dict(persistent_spruce=True);raw,cx,cz,q=self.fixture(p,'minecraft:spruce_log',**kw)
    self.assertEqual(parse_chunk(raw,cx,cz,**kw),{q:'minecraft:spruce_log'})
    self.assertEqual(raw,self.fixture(p,'minecraft:spruce_log',rushwater_marsh_sources=True,**kw)[0])
if __name__=='__main__':unittest.main()
