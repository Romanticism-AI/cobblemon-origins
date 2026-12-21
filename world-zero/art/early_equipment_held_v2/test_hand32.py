import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export_hand32 import export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class Hand32(unittest.TestCase):
 def test_exact_and_unbound(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';export(HERE/'hand32_alternatives.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
   self.assertEqual(len(list(out.glob('*.png'))),3)
   self.assertFalse(json.loads((out/'Proof.json').read_text())['native16PreviewReplaced'])
 def test_tamper(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'source.json';v=json.loads((HERE/'hand32_alternatives.json').read_text());v['studies'][0]['rgbaSHA256']='0'*64;p.write_text(json.dumps(v))
   with self.assertRaises(ValueError):export(p,Path(os.environ['ORIGINS_ART_CATALOG']),Path(t)/'review')
if __name__=='__main__':unittest.main()
