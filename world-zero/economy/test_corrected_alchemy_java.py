"""Native Alchemy exact reserve-preserving receipt fixture; synthetic sources."""
from argparse import ArgumentParser
from pathlib import Path
import os,sys,json,unittest
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
from stage33_alchemy_paid import *
from corrected_alchemy_paid import fields,verify,intent,SharedPlan
from corrected_profession_sources import CorrectedSources,PITH,WOODLAND,GEOMETRY
from uuid import UUID
U=lambda n:str(UUID(int=n))
def one(book):
 source=book.alchemy;owner,world,session,deploy=map(U,(1,2,3,4));other=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);head=Snapshot(owner,world,session,0,None,7,(other,)*41,Progress());result=[]
 for i,(realm,q) in enumerate([(1,1),(1,1),(1,2),(3,2)],1):
  r=Request(owner,world,session,U(10+i),100*i,realm,q);v=source.recipes[realm,q];cells=[other]*41;cells[17]=None;cells[0]=Cell(v.raw,v.raw_cost+v.raw_reserve,None,None);cells[1]=Cell(commodity(v.material,v.material_grade),1,v.material,v.material_grade);cells[40]=Cell(commodity(v.material,3),v.material_reserve,v.material,3);b=replace(head,cells=tuple(cells));g=Gate(r,'a'*64,'b'*64,'c'*64,True,True,True);t=project(source,r,b,g);scope=SharedPlan(book.stage,book.geometry,book.packset,world,deploy,owner,session,r.nonce,'ALCHEMY',i,r.tick,r.tick+70,intent(book,t));result.append((book,t,scope,r.tick+1));head=t.after
 return result
def fixture():
 providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();out=[]
 for stage,var in ((PITH,'ORIGINS_CORRECTED_PITH'),(WOODLAND,'ORIGINS_CORRECTED_WOODLAND')):
  out.extend(one(CorrectedSources(stage,Path(os.environ[var]).read_bytes(),providers)))
 return out
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(book,t,s,tick),before=asdict(t.before),after=asdict(t.after)) for book,t,s,tick in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_four_detached_native_wire(self):
  path=os.getenv('ORIGINS_CORRECTED_ALCHEMY_JAVA_GOLDEN')
  if not path:self.skipTest('native Java detached golden required')
  rows=[json.loads(r.split('CORRECTED_ALCHEMY_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'CORRECTED_ALCHEMY_GOLDEN ' in r];self.assertEqual(len(rows),8)
  for (book,t,s,tick),o in zip(fixture(),rows):
   self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeGameSave'],False);raw=o['raw'].encode('ascii');v=verify(book,t,s,tick,Wire(raw,bytes.fromhex(o['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(raw)['nativeFileSha'])
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
