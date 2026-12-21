import os,tempfile,unittest
from pathlib import Path
from export import export
from correct_archived_gui import export as fit
from verify_stock_codec import roster,MODELS
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'))
class ExactEarlyGuardianCodec(unittest.TestCase):
 def test_exact_models_and_tamper(self):
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';export(CAT,a);fit(b);p=list(a.rglob('form.json'))+list(b.rglob('form.json'))
   self.assertEqual(len(roster(p)),6);self.assertEqual(sum(MODELS.values()),156)
   with self.assertRaises(ValueError):roster(p[:-1])
   p[0].write_bytes(p[0].read_bytes()+b' ')
   with self.assertRaises(ValueError):roster(p)
if __name__=='__main__':unittest.main()
