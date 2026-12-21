import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review import review
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class OverlapStudy(unittest.TestCase):
 def test_target_form_and_metric(self):
    old,new,p=review(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']))
    self.assertEqual(len(old),9);self.assertEqual(len(new),5)
    self.assertTrue(all(r['alternativeAlphaJaccard']<=r['priorAlphaJaccard'] for r in p['pairs']))
    self.assertLess(p["pairs"][0]['alternativeAlphaJaccard'],.8)
    self.assertFalse(p['mountAuthorized'])
 def test_tamper(self):
    with TemporaryDirectory() as t:
        out=Path(t)/'manual.json';v=json.loads((HERE/'manual.json').read_text());v['studies'][0]['proof']['rgbaSHA256']='0'*64;out.write_text(json.dumps(v))
        with self.assertRaises(ValueError):review(out,Path(os.environ['ORIGINS_ART_CATALOG']))
if __name__=='__main__':unittest.main()
