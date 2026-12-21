import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export_review import export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II source')
class DrawBowReview(unittest.TestCase):
 def test_geometry_exact_and_connected(self):
    with TemporaryDirectory() as t:
      out=Path(t)/'draw';p=export(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
      self.assertEqual(p['connectedCuboids'],22);self.assertEqual(p['unchangedNonCentralCordCuboids'],19)
      self.assertEqual(p['faces'],132);self.assertEqual(p['oldApertureWitnessesPreserved'],54)
      self.assertFalse(p['mountAuthorized']);self.assertTrue(p['displayUnchanged']);self.assertFalse(list(out.rglob('pack.mcmeta')))
      self.assertEqual(json.loads((out/'Drift-Reed-Bow-Draw.bbmodel').read_text())['name'],'Drift Reed Bow')
 def test_refuse_unattached_string_and_activation(self):
    for mutate in (lambda v:v.update(unbound=False),lambda v:v['parts'][0][3].__setitem__(0,0),lambda v:v['parts'][2][3].__setitem__(2,0)):
      with TemporaryDirectory() as t:
        p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
        with self.assertRaises(ValueError):export(p,Path(os.environ['ORIGINS_ART_CATALOG']),Path(t)/'draw')
if __name__=='__main__':unittest.main()
