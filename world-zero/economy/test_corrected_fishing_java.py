"""Detached actual native player-file Fishing XP marker proofs, synthetic spawn evidence."""
from argparse import ArgumentParser
from pathlib import Path
import os,sys,json,unittest
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
from corrected_fishing_paid import *
from stage33_cook_paid import fingerprint
from uuid import UUID
U=lambda n:str(UUID(int=n))
def signed(schema,fields,key):
 raw=canonical(fields);return Wire(raw,digest(key,(schema+'\0').encode()+raw,'sha256'))
def fixture():
 book=Book(STAGE,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes());owner,world,session,deploy=map(U,(1,2,3,4));other=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);rod=Cell(fingerprint('{count:1,id:"minecraft:fishing_rod"}'),1,None,None);cells=[other]*41;cells[7]=rod;head=Snapshot(owner,world,session,0,None,7,tuple(cells),Progress());out=[]
 for i in (1,2,3):
  tick=800*i;r=Ready(owner,world,deploy,session,U(10+i),U(20+i),tick,10+i,rod.digest,'a'*64,'b'*64);rw=signed(READY,r.fields(),b'r'*32);o=order(book,r,head,rw,b'r'*32);scope=Plan(STAGE,GEOMETRY,PACKSET,world,deploy,owner,session,r.nonce,'FISHING',i,tick,tick+60,h(canonical(asdict(o))))
  if i==2:
   e=Empty(owner,world,deploy,session,r.nonce,r.bobber,o.ready_sha,r.lease_sha,tick+1,r.callback_tick+1,True,True,True,'c'*64);t=known_empty(o,e,signed(EMPTY,e.fields(),b'e'*32),b'e'*32)
  else:
   sp=Spawn(owner,world,deploy,session,r.nonce,r.bobber,o.ready_sha,r.lease_sha,U(30+i),U(40+i),tick+1,r.callback_tick+1,True,True);sw=signed(SPAWN,sp.fields(),b's'*32);es=EntitySave(owner,world,deploy,session,r.nonce,r.bobber,sp.entity,sp.pokemon,h(sw.raw),tick+2,'d'*64,'f'*64,True);t=successful(o,sp,sw,es,signed(ENTITY,es.fields(),b'n'*32),b's'*32,b'n'*32)
  out.append((t,scope,tick+3));head=t.after
 return out
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(t,s,tick),before=asdict(t.order.before)) for t,s,tick in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_native_fishing_player_file_goldens(self):
  path=os.getenv('ORIGINS_CORRECTED_FISHING_JAVA_GOLDEN')
  if not path:self.skipTest('actual detached native golden required')
  rows=[json.loads(r.split('CORRECTED_FISHING_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'CORRECTED_FISHING_GOLDEN ' in r];self.assertEqual(len(rows),3)
  for (t,s,tick),o in zip(fixture(),rows):
   self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeGameSave'],False);raw=o['raw'].encode('ascii');v=verify(t,s,tick,Wire(raw,bytes.fromhex(o['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(raw)['nativeFileSha'])
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
