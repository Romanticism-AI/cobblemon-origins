"""Cross-language fixture, never native save proof or live signer."""
import json,os,unittest
from pathlib import Path
from uuid import UUID
from capture_ball_economy_review import Snapshot,Cell,StockRegistry,ITEMS,GEOMETRY,COBBLEMON
from capture_stock_native_wire import verify

class Golden(unittest.TestCase):
 def test_actual_detached_java_inventory_fixture(self):
  path=os.getenv('ORIGINS_CAPTURE_STOCK_JAVA_GOLDEN')
  if not path:self.skipTest('detached Java fixture output not supplied')
  marker='CAPTURE_STOCK_WIRE_GOLDEN '
  line=next(row.split(marker,1)[1] for row in Path(path).read_text().splitlines() if marker in row)
  obj=json.loads(line);self.assertIs(obj['fixtureOnly'],True);self.assertIs(obj['nativeSavedProof'],False)
  m=json.loads(obj['raw']);reg=StockRegistry(m['world'],GEOMETRY,COBBLEMON,tuple(zip(ITEMS,m['stockDigests'])),True)
  before=Snapshot(m['owner'],m['world'],m['realm'],3,1,1,0,None,tuple(None if v is None else Cell(**v) for v in obj['before']),tuple(m['creditsBefore']))
  after=Snapshot(m['owner'],m['world'],m['realm'],3,1,1,1,m['nonce'],tuple(None if v is None else Cell(**v) for v in obj['after']),tuple(m['creditsAfter']))
  result=verify(obj['raw'].encode('ascii'),bytes.fromhex(obj['tag']),b'k'*32,reg,'harvest_raw_copper',b'capture-wire-fixture-only',before,after,session=m['session'],tick=m['tick'],selected=m['selected'])
  self.assertEqual(result,'e'*64)
  self.assertEqual([i for i,(a,b) in enumerate(zip(before.cells,after.cells)) if a!=b],[7])
  self.assertEqual(after.cells[7].count,64);self.assertEqual(before.cells[1],after.cells[1]);self.assertEqual(before.cells[40],after.cells[40])
if __name__=='__main__':unittest.main()
