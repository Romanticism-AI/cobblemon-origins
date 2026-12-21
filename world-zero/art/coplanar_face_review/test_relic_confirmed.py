from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest
from export_relic_confirmed import export
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact signed catalog')
class RelicPlaneReview(unittest.TestCase):
 def test_single_face_repairs_only(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(Path(os.environ['ORIGINS_ART_CATALOG']),out)
   self.assertEqual([r['family'] for r in p['items']],['F085','F024'])
   self.assertTrue(all(len(r['changedScalarFields'])==1 and r['allOtherGeometryUVDisplayAtlasIconUnchanged'] for r in p['items']))
   self.assertFalse(p['nativeClientObserved']);self.assertFalse(p['mountAuthorized'])
if __name__=='__main__':unittest.main()
