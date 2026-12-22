from argparse import ArgumentParser
from dataclasses import asdict,replace
from pathlib import Path
import json,os,unittest
from test_capture_stock_throw_correlation_java import fixture as throw_fixture,id
from capture_ball_economy_review import APR,BALL,Cell,canon,h
from capture_ball_throw_journal import projection
from capture_stock_barter import FencePlan
from capture_stock_throw_correlation import Binding,PaidThrowEvidence
from capture_stock_miss_return import Request,plan,verify,miss_fields,MISS

def fixture(source):
 reg,throw,f,n,seat=throw_fixture(source)
 cells=list(throw.before.cells);cells[1]=Cell(APR,reg.get(APR),4,True);s=replace(throw.before,cells=tuple(cells),credits=(4,0,0,4))
 throw=projection(reg,throw.request,s);f=replace(f,intent=h(canon(asdict(throw))))
 paid=PaidThrowEvidence(f,Binding(seat,n.nativeOriginal,n.pokemon),n,'a'*64,'e'*64)
 req=Request(id(70),s.owner,s.world,s.realm,throw.request.session,throw.request.nonce,id(71),310,320,380,throw.request.slot,throw.request.slot,'c'*64,'d'*64)
 p=plan(reg,req,throw.after,paid,throw.after)
 scope=FencePlan(reg.world,f.deployment,s.owner,f.session,req.nonce,'CAPTURE_STOCK',4,320,380,h(canon(asdict(p))))
 miss=canon([MISS,miss_fields(p,paid,321)])
 return reg,throw,f,n,seat,p,scope,miss
def gen(source,path):
 reg,t,f,n,seat,p,s,miss=fixture(source)
 Path(path).write_bytes(canon(dict(order=asdict(t),fence=f.body(),stockDigests=[v for _,v in reg.unit_digests],tick=n.actualTick,selected=t.request.slot,native=asdict(n),seat=asdict(seat),returnOrder=asdict(p),returnFence=s.body(),missProofSha=h(miss),returnTick=321))+b'\n')
class Golden(unittest.TestCase):
 def test_actual_native_return_marker_wire(self):
  src=os.getenv('ORIGINS_CAPTURE_STOCK_JAVA_GOLDEN');out=os.getenv('ORIGINS_CAPTURE_MISS_RETURN_JAVA_GOLDEN')
  if not src or not out:self.skipTest('exact detached Java missed-return fixture required')
  reg,_,_,_,_,p,s,miss=fixture(src);o=json.loads(next(r.split('CAPTURE_STOCK_MISS_RETURN_GOLDEN ',1)[1] for r in Path(out).read_text().splitlines() if 'CAPTURE_STOCK_MISS_RETURN_GOLDEN ' in r))
  self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeSavedProof'],False)
  self.assertEqual(verify(o['raw'].encode('ascii'),bytes.fromhex(o['tag']),b'r'*32,reg,p,s,321,h(miss)),'f'*64)
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--fixture-stock');ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.fixture_stock and a.emit_path:gen(a.fixture_stock,a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
