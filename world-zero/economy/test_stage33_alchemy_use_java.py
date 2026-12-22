"""Exact native Night Vision codec/effect chain and offhand field use goldens."""
from argparse import ArgumentParser
from pathlib import Path
import os,sys,json,unittest
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
from stage33_alchemy_use import *
from uuid import UUID
U=lambda n:str(UUID(int=n))
def fixture():
 book=object.__new__(Book);book.recipes=recipes();o,w,s,d=map(U,(1,2,3,4));other=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);speed=Effect('minecraft:speed','{duration:80,id:"minecraft:speed",show_icon:1b}');head=Snapshot(o,w,s,0,None,7,(other,)*41,Progress(),(speed,));out=[]
 for i,(realm,q,tick,active) in enumerate([(1,1,100,10),(1,2,10000,1210),(3,2,11000,1211)],1):
  r=Request(o,w,s,U(10+i),tick,realm,q,'pith_west' if realm==1 else 'dry_fan',active,0,None if realm==1 else U(99));g=Gate(r,'a'*64,'b'*64,'c'*64,True,True,True);v=book.recipes[realm,q];cells=[other]*41;cells[40]=Cell(v.output,1,None,None)
  if realm==3:cells[7]=Cell(tool_digest('owrh_uses3'),1,None,None)
  b=replace(head,cells=tuple(cells),effects=(speed,) if realm==1 else head.effects);t=project(book,r,b,g);scope=SharedPlan(w,d,o,s,r.nonce,'ALCHEMY_USE',i,tick,tick+60,h(payload(t)));out.append((t,scope,tick));head=t.after
 return out
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(t,s,tick),before=asdict(t.before),after=asdict(t.after)) for t,s,tick in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_three_native_effect_goldens(self):
  path=os.getenv('ORIGINS_STAGE33_ALCHEMY_USE_JAVA_GOLDEN')
  if not path:self.skipTest('native Java detached golden required')
  rows=[json.loads(r.split('STAGE33_ALCHEMY_USE_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'STAGE33_ALCHEMY_USE_GOLDEN ' in r];self.assertEqual(len(rows),3)
  for (t,s,tick),o in zip(fixture(),rows):
   self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeGameSave'],False);raw=o['raw'].encode('ascii');v=verify(t,s,tick,Wire(raw,bytes.fromhex(o['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(raw)['nativeFileSha'])
  row=next(json.loads(r.split('STAGE33_CHALK_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'STAGE33_CHALK_GOLDEN ' in r)
  t,s,tick=fixture()[-1];expected=dict(schema='origins/stage33-private-chalk-display/1',stage=STAGE,geometry=GEOMETRY,owner=s.owner,world=s.world,deployment=s.deployment,session=s.session,tick=tick+1,expires=t.after.progress.chalk_due_world,leaveCount=t.request.leave_count,revision=t.after.revision,nonce=s.nonce,headSha=h(canonical(asdict(t.after.progress))),states={'basalt_shoulder':1,'calcite_rib':3,'dry_fan':2})
  raw=row['raw'].encode('ascii');self.assertEqual(raw,canonical(expected));self.assertEqual(bytes.fromhex(row['tag']),digest(b'q'*32,CHALK_DISPLAY_DOMAIN+raw,'sha256'))

if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
