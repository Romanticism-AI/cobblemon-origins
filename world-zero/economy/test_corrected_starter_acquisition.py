"""Exact corrected starter tool source, actual native detached six-scope/realm receipts."""
from corrected_starter_acquisition import *
from corrected_profession_sources import PITH,WOODLAND
from corrected_owner_fence import LANES,DOMAIN as FENCE
from uuid import UUID
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
import unittest
U=lambda n:str(UUID(int=n))
def books():
 provider=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes()
 return [Book(s,Path(os.environ[v]).read_bytes(),provider) for s,v in ((PITH,'ORIGINS_CORRECTED_PITH'),(WOODLAND,'ORIGINS_CORRECTED_WOODLAND'))]
def fixture():
 result=[];other=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None)
 for b in books():
  for realm in (1,2,3):
   q=Issue(U(realm+10),U(1),U(2),U(realm+20),U(realm+30),realm,2,U(realm+40),100,7,'a'*64,str(realm)*64);cells=[other]*41;cells[17]=None;t=project(q,tuple(cells));s=Plan(b.sources.stage,b.sources.geometry,b.sources.packset,q.world,q.deployment,q.owner,q.session,q.nonce,'TOOL_ISSUE',1,q.tick,q.tick+60,intent(b,t));result.append((b,t,s))
 return result
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(b,t,s,101),before=dict(cells=[asdict(c) if c else None for c in t.before]),after=dict(cells=[asdict(c) if c else None for c in t.after])) for b,t,s in fixture()])+b'\n')
class FH:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 def exact_corrected_native_origin_class_and_issue_court(self,*a):return True
 def exact_no_native_issued_or_historical_starter(self,*a):return True
 def exact_starter_inventory(self,*a):return self.cells
 def exact_starter_issue_frozen(self,*a):return True
 def exact_starter_saved_tick(self,*a):return 101
 def exact_starter_native_wire(self,*a):return self.wire
 def exact_starter_issue_same_file(self,*a):return True
class Test(unittest.TestCase):
 def test_six_native_issue_and_released_custody(self):
  path=os.getenv('ORIGINS_CORRECTED_STARTER_TOOL_GOLDEN')
  if not path:self.skipTest('native detached actual tool codec and saved marker required')
  rows=[json.loads(r.split('CORRECTED_STARTER_TOOL_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'CORRECTED_STARTER_TOOL_GOLDEN ' in r];self.assertEqual(len(rows),6)
  for (b,t,s),m in zip(fixture(),rows):
   host=Host();fh=FH();key=b'n'*32;keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};host.cells=t.before
   with TemporaryDirectory() as tmp:
    f=CorrectedOwnerFenceJournal(Path(tmp)/'f',s.world,s.deployment,s.stage,s.geometry,s.packset,keys,b'v'*32,fh);p=Path(tmp)/'issue';j=Journal(p,b,f,key,create=True);fh.ledger=j
    try:
     j.prepare(host,t.request,s);tag=digest(keys['TOOL_ISSUE'],FENCE+b'PLAN\0'+canonical(s.body()),'sha256');f.reserve(s,tag,100);f.start(s,tag,100);j.start(host,s)
     host.cells=t.after;host.wire=Wire(m['raw'].encode(),bytes.fromhex(m['tag']));v=j.recover(host,s)
     with self.assertRaises(ValueError):j.custody(s.owner)
     j.close();j=Journal(p,b,f,key);fh.ledger=j;self.assertEqual(j.recover(host,s),v);tag=digest(keys['TOOL_ISSUE'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled')
     c=j.custody(s.owner);self.assertEqual(c['toolSerial'],t.tool.serial);self.assertEqual(c['toolIssueSHA'],v.receipt);self.assertEqual(c['toolUnitSHA'],t.tool.nativeUnitSha);self.assertEqual(c['wearBefore'],12)
    finally:j.close();f.close()
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
