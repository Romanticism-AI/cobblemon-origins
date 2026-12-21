from pathlib import Path
from uuid import UUID
from dataclasses import replace
import os,unittest,json
from final_gather_profession_progress import *
from final_gather_xp_wire import encode,decode_ack,native_mark
class GatherXpWireTest(unittest.TestCase):
 def test_exact_schema_and_ack(self):
  path=os.getenv('ORIGINS_FINAL_PROVIDER_PACKSET')
  if not path:self.skipTest('exact final packset required')
  b=Book(Path(path).read_bytes());u=lambda i:str(UUID(int=i));s=Progress(u(1),u(2),GEOMETRY,0,None,(0,719,0));wear=Wear('owrh_uses2',u(1),u(2),u(5),'d'*64,'e'*64,3);p=PaidGather(u(4),u(1),u(2),u(3),GEOMETRY,'stormfern_fiber',3,100,0,600,3,0,0,1,u(5),'d'*64,'a'*64,'b'*64,b.source['stormfern_fiber'][3],True,True,True,(wear,),(replace(wear,uses=0),));m=plan(b,p,s);d=json.loads(encode(m));self.assertEqual(d['mark']['change']['tool_serial'],u(5));ack=dict(schema='origins/final-native-gather-xp-receipt/2',mark=native_mark(m),nativeFileSha='f'*64);self.assertEqual(decode_ack(canon(ack),m),'f'*64)
  for bad in (dict(ack,mark=dict(ack['mark'],xp_after=[0,719,0])),dict(ack,nativeFileSha='no'),dict(ack,extra=True)):
   with self.assertRaises(ValueError):decode_ack(canon(bad),m)
  with self.assertRaises(ValueError):decode_ack(b' '+canon(ack),m)
if __name__=='__main__':unittest.main()
