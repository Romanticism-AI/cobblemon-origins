"""Actual detached native Workshop final-stage paid CAS golden, synthetic source gate."""
from argparse import ArgumentParser
from pathlib import Path
from dataclasses import asdict,replace
import json,os,sys,unittest
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
import corrected_workshop_paid as s
from corrected_profession_sources import PITH,WOODLAND
import workshop_native_cas as w
from test_stage33_workshop_paid import U,eligibility,canonical_pred
from field_gather_wear import material_digest
from corrected_owner_fence import canonical
def fixture(stage):
 var='ORIGINS_CORRECTED_PITH' if stage==PITH else 'ORIGINS_CORRECTED_WOODLAND';book=s.Book(stage,Path(os.environ[var]).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),(WORLD/'profession_chains.json').read_bytes());key='stormfern_wrap'
 cells=[None]*41;cells[0]=w.Cell(material_digest('stormfern_fiber',1),'stormfern_fiber',1,book.catalog['stormfern_fiber',1],4)
 before=w.Snapshot(U(1),U(2),U(3),0,None,0,tuple(cells),w.Progress((0,)*3,(0,)*9,(0,)*3,()))
 r=w.Request(U(20),U(1),U(2),U(3),100,key,1);e=eligibility(book,r,before);p=book.project(r,before,e)
 scope=s.SharedPlan(book.stage,book.geometry,book.packset,U(2),U(4),U(1),U(3),r.nonce,'WORKSHOP',1,100,170,'d'*64)
 bsha='e'*64;g=s.Gate(U(1),U(2),U(4),U(3),r.nonce,key,1,'zapdos',s.profile_sha(scope,p,bsha),(0,0,0),bsha,'f'*64,'a'*64,True,True,True)
 scope=replace(scope,intent=s.intent(book,p,e,g));return book,p,e,g,scope
def generate(path,stage):
 book,p,e,g,scope=fixture(stage);Path(path).write_bytes(canonical(dict(plan=asdict(p),gate=asdict(g),scope=scope.body(),correctedSource=book.identity,xpSource=book.xp_sources['art'],tick=101))+b'\n')
class Test(unittest.TestCase):
 def test_native_same_file_golden(self):
  path=os.getenv('ORIGINS_CORRECTED_WORKSHOP_JAVA_GOLDEN')
  if not path:self.skipTest('exact detached Stage33 Workshop Java fixture required')
  rows=[json.loads(r.split('CORRECTED_WORKSHOP_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'CORRECTED_WORKSHOP_GOLDEN ' in r];self.assertEqual(len(rows),2)
  for o in rows:
   m=json.loads(o['raw']);book,p,e,g,scope=fixture(m['stage']);self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeGameSave'],False)
   raw=o['raw'].encode('ascii');settlement=s.verify(book,p,e,g,scope,101,s.Wire(raw,bytes.fromhex(o['tag'])),b'n'*32)
   self.assertEqual(settlement.native_file,m['nativeFileSha']);self.assertEqual(m['award'],16)
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');ap.add_argument('--stage',default=WOODLAND);a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path,a.stage)
 else:unittest.main(argv=[__file__,*rest])
