import os,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export_review import export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II')
class NonbowFormReview(unittest.TestCase):
 def test_two_precise_geometry_fixes(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
   self.assertEqual([r['retainedOriginalCuboids'] for r in p['items']],[10,25])
   self.assertEqual([r['connectedCuboids'] for r in p['items']],[21,30])
   self.assertEqual([r['oldApertureWitnessPoints'] for r in p['items']],[27,54])
   self.assertEqual([r['faces'] for r in p['items']],[126,180])
   self.assertTrue(all(r['newMinConservativeMargin']>=.85 for r in p['items']));self.assertFalse(p['mountAuthorized'])
   self.assertFalse(list(out.rglob('pack.mcmeta')))
 def test_tamper(self):
  for f in (lambda v:v.update(unbound=False),lambda v:v['studies'][0]['parts'][5][4].__setitem__(2,9)):
   with TemporaryDirectory() as t:
    p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());f(v);p.write_text(json.dumps(v))
    with self.assertRaises(ValueError):export(p,Path(os.environ['ORIGINS_ART_CATALOG']),Path(t)/'out')
if __name__=='__main__':unittest.main()
