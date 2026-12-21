from pathlib import Path
from tempfile import TemporaryDirectory
import json,unittest
from review import export
HERE=Path(__file__).parent
class FocusedProfessionRefinement(unittest.TestCase):
 def test_only_three_exact_refinements(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(HERE/'manual.json',out)
   self.assertEqual({r['key'] for r in p['items']},{'frostiron_ingot','meltwater_cake','reedlock_poultice'})
   self.assertTrue(all(r['refinedHand32RGBA']!=r['firstHand32RGBA'] and r['visualHold'] for r in p['items']))
   self.assertFalse(p['runtimeChanged']);self.assertFalse(p['mountAuthorized']);self.assertFalse(p['priorPackReplaced'])
   self.assertEqual(len(list(out.glob('*.png'))),4)
 def test_tamper(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad';v=json.loads((HERE/'manual.json').read_text());v['unbound']=False;p.write_text(json.dumps(v))
   with self.assertRaises(ValueError):export(p,Path(t)/'out')
if __name__=='__main__':unittest.main()
