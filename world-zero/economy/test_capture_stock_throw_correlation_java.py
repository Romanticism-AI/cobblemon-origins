from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path
from uuid import UUID
import json,os,unittest,re
from test_capture_stock_v2_java_golden import make,id
from capture_ball_economy_review import BALL,canon,h
from capture_ball_throw_journal import ThrowRequest,ThrowStarted,projection
from capture_stock_barter import FencePlan
from capture_stock_v2_wire import verify as verify_common
from capture_stock_throw_correlation import CaptureStageScope,Seat,verify,candidate_policy,ROSTER
def fixture(source):
 reg,craft,_=make(source);before=craft.after
 slot=next(i for i,c in enumerate(before.cells[:9]) if c is not None and c.item==BALL)
 req=ThrowRequest(id(60),before.owner,reg.world,before.realm,id(20),slot,300);p=projection(reg,req,before)
 f=FencePlan(reg.world,id(100),before.owner,id(20),req.nonce,'CAPTURE_STOCK',3,300,380,h(canon(asdict(p))))
 native=ThrowStarted(req.nonce,id(61),id(62),id(63),301,'a'*64)
 seat=Seat(next(k for k,v in candidate_policy(ROSTER).items() if v.realm=='Articuno'),9,h(canon(CaptureStageScope(UUID(f.deployment),UUID(f.world)).fields())),'f'*64,'c'*64,'d'*64)
 return reg,p,f,native,seat
def generate(source,path):
 reg,p,f,n,seat=fixture(source);Path(path).write_bytes(canon(dict(order=asdict(p),fence=f.body(),stockDigests=[v for _,v in reg.unit_digests],tick=n.actualTick,selected=p.request.slot,native=asdict(n),seat=asdict(seat)))+b'\n')
class Golden(unittest.TestCase):
 def test_native_roster_exact_policy(self):
  source=Path(__file__).resolve().parent/'native'/'workshop'/'NativeCaptureThrowCorrelation.java'
  pairs=dict(re.findall(r'Map.entry\("([^"]+)","([^"]+)"\)',source.read_text()))
  self.assertEqual(pairs,{k:v.realm for k,v in candidate_policy(ROSTER).items()})
 def test_throw_java_wire(self):
  src=os.getenv('ORIGINS_CAPTURE_STOCK_JAVA_GOLDEN');out=os.getenv('ORIGINS_CAPTURE_THROW_CORRELATION_JAVA_GOLDEN')
  if not src or not out:self.skipTest('exact detached Java throw fixtures required')
  reg,p,f,n,seat=fixture(src)
  obj=json.loads(next(row.split('CAPTURE_STOCK_THROW_CORRELATION_GOLDEN ',1)[1] for row in Path(out).read_text().splitlines() if 'CAPTURE_STOCK_THROW_CORRELATION_GOLDEN ' in row))
  self.assertIs(obj['fixtureOnly'],True);self.assertIs(obj['nativeSavedProof'],False)
  raw=obj['raw'].encode('ascii');file=verify_common(raw,bytes.fromhex(obj['tag']),b'v'*32,reg,'ball_throw',canon(asdict(p)),p.before,p.after,scope_plan=f,tick=n.actualTick,selected=p.request.slot)
  corr=obj['correlation'].encode('ascii');tag=bytes.fromhex(obj['correlationTag'])
  self.assertEqual(file,'e'*64);self.assertEqual(len(verify(corr,tag,b't'*32,p,n,f,seat,file,h(raw))),64)
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--fixture-stock');ap.add_argument('--emit-path');args,rest=ap.parse_known_args()
 if args.fixture_stock and args.emit_path:generate(args.fixture_stock,args.emit_path)
 else:unittest.main(argv=[__file__,*rest])
