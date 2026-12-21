from pathlib import Path
from uuid import UUID
import os,unittest
from final_gather_node_coordinator import Book,event_id,GEOMETRY,canon
from final_gather_hit_wire import decode
class FinalHitWireTest(unittest.TestCase):
 def test_exact_alias_shared_pool_and_malformed_refusal(self):
  a=os.getenv('ORIGINS_FINAL_PROVIDER_PACKSET');b=os.getenv('ORIGINS_NATIVE_STORMFERN_MARKER_CANDIDATE')
  if not a or not b:self.skipTest('exact 33/marker source required')
  book=Book(Path(a).read_bytes(),Path(b).read_bytes());u=lambda n:str(UUID(int=n));site=book.sites['windfold_bank'];hit=dict(event=event_id(u(1),u(4),site.pool,110),owner=u(1),world=u(2),session=u(3),stage=GEOMETRY,alias=site.alias,pool=site.pool,marker=u(4),serial=u(5),tick=110,source=site.source,origin=2,leave_count=7,direct=True,authenticated=True,loaded=True,grounded=True);env=dict(schema='origins/final-native-gather-hit/1',provider=site.provider,hit=hit);self.assertEqual(decode(canon(env),book).pool,'stormfern_bank')
  for bad in (dict(env,provider='a'*64),dict(env,hit=dict(hit,alias='reedlock_bank')),dict(env,hit=dict(hit,pool='stormfern_clay')),dict(env,hit=dict(hit,authenticated=False)),dict(env,hit=dict(hit,event=u(6)))):
   with self.assertRaises(ValueError):decode(canon(bad),book)
  with self.assertRaises(ValueError):decode(b' '+canon(env),book)
if __name__=='__main__':unittest.main()
