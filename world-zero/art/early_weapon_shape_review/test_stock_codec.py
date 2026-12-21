import os,tempfile,unittest
from pathlib import Path
from export import export
from verify_stock_codec import roster,MODELS
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'))
class ExactStockCodecRoster(unittest.TestCase):
 def test_exact_models_and_tamper_refusal(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t)/'export';export(CAT,root);p=list(root.rglob('form.json'))
   self.assertEqual(len(roster(p)),5);self.assertEqual(sum(MODELS.values()),88)
   with self.assertRaises(ValueError):roster(p[:-1])
   p[0].write_bytes(p[0].read_bytes()+b' ')
   with self.assertRaises(ValueError):roster(p)
if __name__=='__main__':unittest.main()
