"""Native detached exact Lockbank four paid wear/clay transitions."""
from argparse import ArgumentParser
from pathlib import Path
import os,sys,json,unittest
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
from stage33_lockbank_paid import *
U=lambda i:str(UUID(int=i))
def fixture():
 o,w,d,s,m,serial=map(U,(1,2,3,4,5,6));head=Head(o,serial,'a'*64,'b'*64,'c'*64,12);node=Node();result=[]
 for i in range(1,5):
  cells=[Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None)]*41;cells[7]=Cell(fingerprint(tool_text(o,serial,head.uses)),1,None,None);cells[17]=None;cells=tuple(cells)
  for tick in (i*800,i*800+9,i*800+18):
   q=Hit(o,w,d,s,m,serial,U(99),tick,0,3,7,head.uses,cells[7].digest,head.issuer,head.discovery,head.practical);q=replace(q,event=event_id(q));t=transition(node,head,q,h(canonical(q.fields())),cells)
   if type(t) is Node:node=t
  assert type(t) is Order
  scope=Plan(w,d,o,s,q.event,'HARVEST',i,q.tick,q.tick+60,h(canonical(asdict(t))));result.append((t,scope,q.tick+1));node=t.afterNode;head=t.afterHead
 return result
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(o,s,tick),before=[asdict(c) if c else None for c in o.beforeCells],after=[asdict(c) if c else None for c in o.afterCells]) for o,s,tick in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_exact_four_native(self):
  path=os.getenv('ORIGINS_STAGE33_LOCKBANK_JAVA_GOLDEN')
  if not path:self.skipTest('native Java detached golden required')
  rows=[json.loads(r.split('STAGE33_LOCKBANK_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'STAGE33_LOCKBANK_GOLDEN ' in r];self.assertEqual(len(rows),4)
  for (o,s,tick),m in zip(fixture(),rows):
   self.assertIs(m['fixtureOnly'],True);self.assertIs(m['nativeGameSave'],False);raw=m['raw'].encode('ascii');v=verify(o,s,tick,Wire(raw,bytes.fromhex(m['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(raw)['nativeFileSha'])
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
