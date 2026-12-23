"""Detached native corrected Salve same-file offhand/effect/cooldown proofs."""
from corrected_salve_use import *
from argparse import ArgumentParser
from uuid import UUID
from stage33_cook_paid import fingerprint
import unittest
U=lambda n:str(UUID(int=n))
def fixture():
 book=Book(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes());o,w,s,d=map(U,(1,2,3,4));other=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);head=Snapshot(o,w,s,0,None,7,(other,)*41,Progress(),());out=[]
 for i,(q,tick,active) in enumerate([(1,100,20),(2,10000,1240)],1):
  r=Request(o,w,s,U(10+i),tick,tick+20,1,q,'pith_west',active-20,active,0);g=Gate(r,'a'*64,'b'*64,'c'*64,True,True,True);v=book.pure.recipes[1,q];cells=[other]*41;cells[40]=Cell(v.output,1,None,None);b=replace(head,cells=tuple(cells),effects=());t=project(book,r,b,g);p=Plan(book.stage,book.geometry,book.packset,w,d,o,s,r.nonce,'ALCHEMY_USE',i,tick,tick+60,intent(book,t));out.append((book,t,p,r.due));head=t.after
 return out
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(book,t,p,tick),before=asdict(t.before),after=asdict(t.after)) for book,t,p,tick in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_corrected_native_effect_goldens(self):
  path=os.environ['ORIGINS_CORRECTED_SALVE_USE_GOLDEN'];rows=[json.loads(r.split('CORRECTED_SALVE_USE_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'CORRECTED_SALVE_USE_GOLDEN ' in r];self.assertEqual(len(rows),2)
  for (book,t,p,tick),o in zip(fixture(),rows):
   self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeGameSave'],False);raw=o['raw'].encode('ascii');v=verify(book,t,p,tick,Wire(raw,bytes.fromhex(o['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(raw)['nativeFileSha'])
   with self.assertRaises(ValueError):verify(book,t,p,tick+1,Wire(raw,bytes.fromhex(o['tag'])),b'n'*32)
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
