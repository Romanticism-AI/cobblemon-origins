from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest
from export_axis_confirmed import export
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact catalog')
class AxisConfirmedReview(unittest.TestCase):
 def test_two_confirmed_repairs(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(Path(os.environ['ORIGINS_ART_CATALOG']),out)
   self.assertEqual([len(r['changedScalarFields']) for r in p['items']],[2,3])
   self.assertEqual([len(r['exactFormerCoincidentFaceWitnesses']) for r in p['items']],[2,3])
   self.assertEqual([r['cuboids'] for r in p['items']],[31,25]);self.assertTrue(all(r['allOtherGeometryUVDisplayAtlasIconUnchanged'] for r in p['items']))
   self.assertFalse(p['mountAuthorized']);self.assertFalse(list(out.rglob('pack.mcmeta')))
if __name__=='__main__':unittest.main()
