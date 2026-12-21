import tempfile,unittest
from pathlib import Path
from export import export
from verify_stock_codec import roster,MODELS
class ExactModelRoster(unittest.TestCase):
 def test_exact_and_tamper(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t)/'export';export(root);p=list(root.rglob('form.json'))
   self.assertEqual(len(roster(p)),6);self.assertEqual(sum(MODELS.values()),124)
   with self.assertRaises(ValueError):roster(p[:-1])
   p[0].write_bytes(p[0].read_bytes()+b' ')
   with self.assertRaises(ValueError):roster(p)
if __name__=='__main__':unittest.main()
