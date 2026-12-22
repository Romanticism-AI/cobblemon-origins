"""Actual detached native Workshop final-stage paid CAS golden, synthetic source gate."""
from argparse import ArgumentParser
from pathlib import Path
from dataclasses import asdict,replace
import json,os,sys,unittest
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
import stage33_workshop_paid as s
import workshop_native_cas as w
from test_stage33_workshop_paid import U,eligibility,canonical_pred
from field_gather_wear import material_digest
from stage33_owner_fence import canonical
def fixture():
 data=json.loads((WORLD/'profession_chains.json').read_text());key='stormfern_wrap';book=object.__new__(s.Book);book.stage=s.GEOMETRY;book.workshop=w.WORKSHOP;book.graph=w.GRAPH;book.recipes={};book.catalog={};book.xp_sources={'art':'a'*64}
 for q in (1,2,3):
  spec=w.result(data,key,q);native=w.native_output(key,q,data['items'][key]);selector=w.digest(canonical_pred(data,key,q));book.catalog[key,q]=selector
  sels=tuple(('stormfern_fiber',g,canonical_pred(data,'stormfern_fiber',g)) for g in range(q,4))
  book.recipes[key,q]=w.Recipe(key,20,'zapdos','art',q,(('stormfern_fiber',2),),sels,spec,selector,native,8+2*(q-1),8,s.PRACTICE[q],False,'b'*64,'c'*64);book.catalog['stormfern_fiber',q]=w.digest(canonical_pred(data,'stormfern_fiber',q))
 cells=[None]*41;cells[0]=w.Cell(material_digest('stormfern_fiber',1),'stormfern_fiber',1,book.catalog['stormfern_fiber',1],4)
 before=w.Snapshot(U(1),U(2),U(3),0,None,0,tuple(cells),w.Progress((0,)*3,(0,)*9,(0,)*3,()))
 r=w.Request(U(20),U(1),U(2),U(3),100,key,1);e=eligibility(book,r,before);p=book.project(r,before,e)
 scope=s.SharedPlan(U(2),U(4),U(1),U(3),r.nonce,'WORKSHOP',1,100,170,'d'*64)
 bsha='e'*64;g=s.Gate(U(1),U(2),U(4),U(3),r.nonce,key,1,'zapdos',s.profile_sha(scope,p,bsha),(0,0,0),bsha,'f'*64,'a'*64,True,True,True)
 scope=replace(scope,intent=s.h(s.payload(p,e,g)));return book,p,e,g,scope
def generate(path):
 book,p,e,g,scope=fixture();Path(path).write_bytes(canonical(dict(plan=asdict(p),gate=asdict(g),scope=scope.body(),xpSource=book.xp_sources['art'],tick=101))+b'\n')
class Test(unittest.TestCase):
 def test_native_same_file_golden(self):
  path=os.getenv('ORIGINS_STAGE33_WORKSHOP_JAVA_GOLDEN')
  if not path:self.skipTest('exact detached Stage33 Workshop Java fixture required')
  book,p,e,g,scope=fixture();o=json.loads(next(r.split('STAGE33_WORKSHOP_GOLDEN ',1)[1] for r in Path(path).read_text().splitlines() if 'STAGE33_WORKSHOP_GOLDEN ' in r))
  self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeGameSave'],False)
  raw=o['raw'].encode('ascii');settlement=s.verify(book,p,e,g,scope,101,s.Wire(raw,bytes.fromhex(o['tag'])),b'n'*32)
  self.assertEqual(settlement.native_file,json.loads(raw)['nativeFileSha']);self.assertEqual(json.loads(raw)['award'],16)
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
