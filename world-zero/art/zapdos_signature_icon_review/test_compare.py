import os,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from compare import review,export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class SignedRealmReview(unittest.TestCase):
 def test_focus_and_preservation(self):
  cat=Path(os.environ['ORIGINS_ART_CATALOG'])
  old,new,proof=review(HERE/'manual.json',cat)
  self.assertEqual(len(old),6);self.assertEqual(len(new),4)
  self.assertTrue(all(r['visualHold'] for r in proof))
  with TemporaryDirectory() as t:
   out=Path(t)/'review';export(HERE/'manual.json',cat,out)
   p=json.loads((out/'Proof.json').read_text())
   self.assertEqual(len(p['retainedClearerOriginals']),2)
   self.assertFalse(p['mountAuthorized'])
 def test_tamper(self):
  cat=Path(os.environ['ORIGINS_ART_CATALOG'])
  for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0].update(name='Other'),lambda v:v['studies'][0]['proof'].update(rgbaSHA256='0'*64)):
   with TemporaryDirectory() as t:
    p=Path(t)/'manual.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
    with self.assertRaises(ValueError):review(p,cat)
if __name__=='__main__':unittest.main()
