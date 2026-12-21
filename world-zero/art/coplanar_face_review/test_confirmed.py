from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest,json
from export_confirmed import export
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact signed source')
class ConfirmedCoplanarReview(unittest.TestCase):
 def test_target_only_two_exact_items(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'out';p=export(Path(os.environ['ORIGINS_ART_CATALOG']),out)
   self.assertEqual([r['family'] for r in p['items']],['F038','F045'])
   self.assertEqual([len(r['changedScalarFields']) for r in p['items']],[1,6])
   self.assertEqual([len(r['exactFormerCoincidentFaceWitnesses']) for r in p['items']],[1,7])
   self.assertTrue(all(r['allOtherGeometryUVDisplayAtlasIconUnchanged'] for r in p['items']))
   self.assertFalse(p['mountAuthorized']);self.assertFalse(list(out.rglob('pack.mcmeta')))
 def test_wrong_catalog_refused(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad';p.write_text('{}')
   with self.assertRaises(ValueError):export(p,Path(t)/'out')
if __name__=='__main__':unittest.main()
