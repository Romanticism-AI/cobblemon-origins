from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path
import json,os,unittest
from test_capture_barter_java_golden import fixture,id
from capture_ball_economy_review import Request,plan,canon,h
from capture_stock_barter import FencePlan,credit_head
from capture_stock_v2_wire import verify

def make(source):
 reg,barter,_,_=fixture(source);before=barter.apricorn.after
 req=Request(id(30),before.owner,reg.world,before.realm,'artisan_assemble',200,True,True,True,True)
 p=plan(reg,req,before)
 f=FencePlan(reg.world,id(100),before.owner,id(20),req.nonce,'CAPTURE_STOCK',2,230,280,h(canon(asdict(p))))
 return reg,p,f
def generate(source,path):
 reg,p,f=make(source);Path(path).write_bytes(canon(dict(order=asdict(p),fence=f.body(),stockDigests=[v for _,v in reg.unit_digests],tick=240,selected=3))+b'\n')
class Golden(unittest.TestCase):
 def test_v2_java_wire(self):
  src=os.getenv('ORIGINS_CAPTURE_STOCK_JAVA_GOLDEN');path=os.getenv('ORIGINS_CAPTURE_STOCK_V2_JAVA_GOLDEN')
  if not src or not path:self.skipTest('exact detached Java stock v2 fixtures required')
  reg,p,f=make(src);obj=json.loads(next(row.split('CAPTURE_STOCK_V2_WIRE_GOLDEN ',1)[1] for row in Path(path).read_text().splitlines() if 'CAPTURE_STOCK_V2_WIRE_GOLDEN ' in row))
  self.assertIs(obj['fixtureOnly'],True);self.assertIs(obj['nativeSavedProof'],False)
  raw=obj['raw'].encode('ascii')
  self.assertEqual(verify(raw,bytes.fromhex(obj['tag']),b'v'*32,reg,p.request.action,canon(asdict(p)),p.before,p.after,scope_plan=f,tick=240,selected=3),'e'*64)
  self.assertEqual(json.loads(raw)['creditHeadBefore'],credit_head(reg,p.before))
if __name__=='__main__':
 parser=ArgumentParser();parser.add_argument('--fixture-stock');parser.add_argument('--emit-path');args,rest=parser.parse_known_args()
 if args.fixture_stock and args.emit_path:generate(args.fixture_stock,args.emit_path)
 else:unittest.main(argv=[__file__,*rest])
