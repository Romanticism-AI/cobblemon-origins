from corrected_starter_parts import *
from test_corrected_starter_harvest import fixture as harvest_fixture
from types import SimpleNamespace
from argparse import ArgumentParser
import unittest
def fixture():
 path=Path(os.environ['ORIGINS_CORRECTED_STARTER_HARVEST_GOLDEN']);rows=[json.loads(x.split('CORRECTED_STARTER_HARVEST_GOLDEN ',1)[1]) for x in path.read_text().splitlines() if 'CORRECTED_STARTER_HARVEST_GOLDEN ' in x];out=[]
 for (b,t,s,issue,*_),r in zip(harvest_fixture(),rows):
  if t.site.realm!=1 or t.after.revision!=3:continue
  h0=SimpleNamespace(book=b,shared=SimpleNamespace(stage=s.stage,geometry=s.geometry,packset=s.packset));q=Request(s.owner,s.world,s.deployment,s.session,str(UUID(int=999)),3200,7,'c'*64);v=project(q,t.after,t.inventoryAfter);scope=Plan(s.stage,s.geometry,s.packset,s.world,s.deployment,s.owner,s.session,q.nonce,'STARTER_REPAIR_CRAFT',s.revision+1,q.tick,q.tick+60,h(canonical(dict(source=source(h0),order=asdict(v)))));out.append((h0,v,scope,issue,json.loads(r['raw'])))
 return out
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(h0,t,s,3201),issue=issue,harvest=harvest,before=[asdict(c) if c else None for c in t.inventoryBefore],after=[asdict(c) if c else None for c in t.inventoryAfter]) for h0,t,s,issue,harvest in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_actual_detached_kit_both_scopes(self):
  path=os.getenv('ORIGINS_CORRECTED_STARTER_KIT_GOLDEN')
  if not path:self.skipTest('native detached actual Kit goldens required')
  rows=[json.loads(x.split('CORRECTED_STARTER_KIT_GOLDEN ',1)[1]) for x in Path(path).read_text().splitlines() if 'CORRECTED_STARTER_KIT_GOLDEN ' in x];self.assertEqual(len(rows),2)
  for (h0,t,s,*_),row in zip(fixture(),rows):
   v=verify(h0,t,s,3201,Wire(row['raw'].encode(),bytes.fromhex(row['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(row['raw'])['nativeFileSha']);self.assertEqual(t.creditsAfter,(0,0,1))
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
