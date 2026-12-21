import json,os,unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from class_set import export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class CohortTest(unittest.TestCase):
 def test_six_distinct_roles_without_starter_issuance(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';export(HERE/'manual.json',HERE/'hand32.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
   p=json.loads((out/'Proof.json').read_text())
   self.assertEqual({r['role'] for r in p['items']},{'Guardian','Priest','Hunter','Rogue','Mage','Warrior'})
   self.assertEqual(len(list(out.glob('*.png'))),6)
   self.assertEqual(sum(r['nativeSize']==[32,32] for r in p['items']),3)
   self.assertFalse(p['starterAvailabilityClaimed'])
   self.assertTrue(all(r['visualHold'] and not r['mountAuthorized'] for r in p['items']))
if __name__=='__main__':unittest.main()
