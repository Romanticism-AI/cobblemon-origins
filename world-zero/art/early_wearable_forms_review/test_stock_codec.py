import os,tempfile,unittest
from pathlib import Path
from export import export
from verify_stock_codec import roster,MODELS
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'))
class ExactWearableItemCodec(unittest.TestCase):
 def test_exact_models_and_tamper(self):
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'out';export(CAT,a);p=list(a.rglob('form.json'))
   self.assertEqual(len(roster(p)),4);self.assertEqual(sum(MODELS.values()),120)
   with self.assertRaises(ValueError):roster(p[:-1])
   p[0].write_bytes(p[0].read_bytes()+b' ')
   with self.assertRaises(ValueError):roster(p)
if __name__=='__main__':unittest.main()
