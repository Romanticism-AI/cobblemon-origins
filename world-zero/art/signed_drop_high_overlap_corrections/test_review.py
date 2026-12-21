import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review import review
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II source required')
class MaterialOverlapReview(unittest.TestCase):
 def test_targeted_existing_and_new_form_distinction(self):
    old,new,p=review(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']))
    self.assertEqual(len(p['items']),6);self.assertEqual(len(p['retainedHeldAlternatives']),4)
    self.assertTrue(all(r['candidateAlphaJaccard']<r['priorAlphaJaccard'] for r in p['pairs']))
    self.assertLess(p['pairs'][0]['candidateAlphaJaccard'],.8)
    self.assertFalse(p['mountAuthorized'])
 def test_tamper(self):
    with TemporaryDirectory() as t:
        p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());v['studies'][0]['family']='F064';p.write_text(json.dumps(v))
        with self.assertRaises(ValueError):review(p,Path(os.environ['ORIGINS_ART_CATALOG']))
if __name__=='__main__':unittest.main()
