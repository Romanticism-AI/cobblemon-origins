"""Exact authored native Reedglass discovery + durable signed read-only proof."""
from corrected_lockbank_discovery import *
from tempfile import TemporaryDirectory
from uuid import UUID
import unittest
U=lambda n:str(UUID(int=n))
class Test(unittest.TestCase):
 def test_exact_native_wire_and_first_receipt(self):
  path=os.getenv('ORIGINS_LOCKBANK_DISCOVERY_GOLDEN')
  if not path:self.skipTest('actual strict native discovery wire fixture required')
  book=Book(Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())
  line=next(l.split('CORRECTED_LOCKBANK_DISCOVERY_GOLDEN ',1)[1].strip() for l in Path(path).read_text().splitlines() if 'CORRECTED_LOCKBANK_DISCOVERY_GOLDEN ' in l);raw,tag=map(bytes.fromhex,line.split(':'))
  with TemporaryDirectory() as tmp:
   p=Path(tmp)/'discovery';j=Journal(p,book,U(1),U(2),'a'*64,b'Z'*32,create=True)
   self.assertIsNone(j.receipt(U(3)))
   with self.assertRaises(ValueError):j.ingest(raw,tag,U(778),2**34)
   with self.assertRaises(ValueError):j.ingest(raw,tag,U(777),2**34+21)
   with self.assertRaises(ValueError):j.ingest(raw,b'x'*32,U(777),2**34)
   self.assertEqual(j.ingest(raw,tag,U(777),2**34),h(raw));self.assertEqual(j.receipt(U(3)),h(raw));self.assertEqual(j.ingest(raw,tag,U(777),2**34),h(raw))
   j.close();j=Journal(p,book,U(1),U(2),'a'*64,b'Z'*32);self.assertEqual(j.receipt(U(3)),h(raw));self.assertIsNone(j.receipt(U(5)));j.close()
if __name__=='__main__':unittest.main()
