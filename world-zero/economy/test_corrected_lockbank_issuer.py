"""Detached exact reserve-preserving paid projection only; no minted authority."""
from corrected_lockbank_issuer import *
from corrected_lockbank_discovery import Book,Journal as Discovery
from uuid import UUID
import unittest
U=lambda n:str(UUID(int=n))
SOURCE='f58332722354249c5453e06b1fae6c9a4be769d37f1d4e2fb3bc64660fef11ba'
class Test(unittest.TestCase):
 def test_exact_grade_payment_and_native_same_file_projection(self):
  book=Book(Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())
  q=Request(U(3),U(1),U(2),U(4),U(10),U(11),2**34,0,'b'*64,'c'*64,'d'*64,'e'*64,3)
  def cell(k,g,n):return Cell(material_unit(k,g),n,k,g)
  cells=[None]*41;cells[1]=cell(KEYS[0],1,2);cells[2]=cell(KEYS[1],1,2);cells[3]=cell(KEYS[0],3,8)
  for wrong in (cell(KEYS[0],3,2),cell(KEYS[0],1,1)):
   t=list(cells);t[1]=wrong
   with self.assertRaises(ValueError):project(q,tuple(t),'a'*64)
  for wrong in (cell(KEYS[1],3,2),cell(KEYS[1],1,1)):
   t=list(cells);t[2]=wrong
   with self.assertRaises(ValueError):project(q,tuple(t),'a'*64)
  t=project(q,tuple(cells),'a'*64);self.assertEqual(t.debits,((1,KEYS[0],1,2),(2,KEYS[1],1,1)));self.assertIsNone(t.after[1]);self.assertEqual(t.after[2].count,1);self.assertEqual(t.after[3],cells[3]);self.assertEqual(t.after[0].digest,fingerprint(tool_text(q.owner,q.serial,12)))
  p=Plan(book.stage,book.geometry,book.packset,q.world,q.deployment,q.owner,q.session,q.nonce,'TOOL_ISSUE',1,q.tick,q.tick+60,intent(SOURCE,t));doc=fields(SOURCE,t,p,q.tick+1)
  out=os.getenv('ORIGINS_LOCKBANK_ISSUER_CASE')
  if out:Path(out).write_bytes(canonical(dict(fields=doc,before=[asdict(c) if c else None for c in t.before],after=[asdict(c) if c else None for c in t.after])))
  golden=os.getenv('ORIGINS_LOCKBANK_ISSUER_GOLDEN')
  if golden:
   raw,tag=map(bytes.fromhex,next(l.split('CORRECTED_LOCKBANK_ISSUER_GOLDEN ',1)[1].strip() for l in Path(golden).read_text().splitlines() if 'CORRECTED_LOCKBANK_ISSUER_GOLDEN ' in l).split(':'));d=json.loads(raw);file=d.pop('nativeFileSha');self.assertEqual(canonical(doc),canonical(d));self.assertTrue(sh(file));self.assertEqual(tag,digest(b'V'*32,(WIRE+'\0').encode()+raw,'sha256'))
if __name__=='__main__':unittest.main()
