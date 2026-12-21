from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,unittest
from export_review import export
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II catalog')
class RearPlaneReview(unittest.TestCase):
 def test_confirmed_coplanar_fix_only(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(Path(os.environ['ORIGINS_ART_CATALOG']),out)
   self.assertAlmostEqual(p['coplanarOverlapArea'],12.3004)
   self.assertEqual(p['correctedTopShoulderRearPlane'],7.16);self.assertTrue(p['allOtherGeometryAndUVUnchanged'])
   self.assertTrue(p['atlasAndInventoryUnchanged']);self.assertEqual(p['cuboids'],37);self.assertFalse(p['mountAuthorized'])
   self.assertEqual(json.loads((out/'Riverhull-Shield-Rear-Plane.bbmodel').read_text())['name'],'Riverhull Shield')
 def test_refuse_wrong_catalog(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'catalog';p.write_text('{}')
   with self.assertRaises(ValueError):export(p,Path(t)/'out')
if __name__=='__main__':unittest.main()
