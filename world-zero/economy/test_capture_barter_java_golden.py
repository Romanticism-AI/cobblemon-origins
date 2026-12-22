"""Generate native cross-language barter fixture and verify exact dual Java wire."""
from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path
from uuid import UUID
import json,os,unittest
from capture_ball_economy_review import StockRegistry,Snapshot,Cell,APR,METAL,ITEMS,GEOMETRY,COBBLEMON,canon
from capture_stock_barter import Request,projection,pair_plans,Wire,joint_proof,credit_head

def id(n):return str(UUID(int=n))
def fixture(stock_golden):
 marker='CAPTURE_STOCK_WIRE_GOLDEN '
 line=next(row.split(marker,1)[1] for row in Path(stock_golden).read_text().splitlines() if marker in row)
 digests=json.loads(json.loads(line)['raw'])['stockDigests']
 registry=StockRegistry(id(99),GEOMETRY,COBBLEMON,tuple(zip(ITEMS,digests)),True)
 a=[None]*41;b=[None]*41;a[0]=Cell(APR,registry.get(APR),8,True);b[3]=Cell(METAL,registry.get(METAL),2,True)
 x=Snapshot(id(1),registry.world,'Articuno',3,1,1,8,id(11),tuple(a),(8,0,0,0))
 y=Snapshot(id(2),registry.world,'Articuno',3,1,1,8,id(12),tuple(b),(0,0,2,0))
 r=Request(id(200),registry.world,'Articuno',id(1),id(20),id(21),id(2),id(22),id(23),100,150)
 p=projection(registry,r,x,y);a,b=pair_plans(registry,p,id(100),1,1)
 return registry,p,a,b
def generate(source,output):
 _,p,a,b=fixture(source)
 Path(output).write_bytes(canon(dict(plan=p.body(),apricornFence=a.body(),metalFence=b.body(),tick=111))+b'\n')
class Golden(unittest.TestCase):
 def test_joint_java_wire(self):
  src=os.getenv('ORIGINS_CAPTURE_STOCK_JAVA_GOLDEN');path=os.getenv('ORIGINS_CAPTURE_BARTER_JAVA_GOLDEN')
  if not src or not path:self.skipTest('exact detached Java fixture outputs required')
  registry,p,a,b=fixture(src);marker='CAPTURE_BARTER_WIRE_GOLDEN '
  line=next(row.split(marker,1)[1] for row in Path(path).read_text().splitlines() if marker in row);native=json.loads(line)
  self.assertIs(native['fixtureOnly'],True);self.assertIs(native['nativeSavedProof'],False)
  aw,bw=(Wire(native[k]['raw'].encode('ascii'),bytes.fromhex(native[k]['tag'])) for k in ('apricorn','metal'))
  proof=joint_proof(registry,p,a,b,aw,bw,b'z'*32,110)
  self.assertEqual((proof.apricornFile,proof.metalFile,proof.savedTick),('e'*64,'f'*64,111))
  self.assertEqual(json.loads(aw.raw)['creditHeadAfter'],credit_head(registry,p.apricorn.after))
  self.assertEqual(json.loads(bw.raw)['creditHeadBefore'],credit_head(registry,p.metal.before))
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--fixture-stock');ap.add_argument('--emit-path');args,rest=ap.parse_known_args()
 if args.fixture_stock and args.emit_path:generate(args.fixture_stock,args.emit_path)
 else:unittest.main(argv=[__file__,*rest])
