from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,unittest
import audit as a
class WeaponCoverage(unittest.TestCase):
 def test_bad_index(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad.json';p.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact inactive'):a.run(p)
 @unittest.skipUnless(os.getenv('ORIGINS_BASIC_INDEX'),'exact inactive index required')
 def test_complete_geometry_and_deterministic_archive(self):
  i=Path(os.environ['ORIGINS_BASIC_INDEX'])
  with TemporaryDirectory() as t:
   x=Path(t)/'x.zip';y=Path(t)/'y.zip';p=a.run(i,x);q=a.run(i,y)
   self.assertEqual(p,q);self.assertEqual(x.read_bytes(),y.read_bytes())
   self.assertEqual(p['modelCount'],45);self.assertEqual(p['cuboidCount'],703);self.assertEqual(p['javaEditorFaceParity'],4218)
   self.assertEqual(p['negativeParserControls'],90);self.assertEqual(set(p['weaponRoleCoverage'].values()),{9})
   self.assertFalse(p['mounted']);self.assertEqual(p['modelSelectorCount'],0)
   with ZipFile(x) as z:
    self.assertEqual(sum(n.endswith('.bbmodel') for n in z.namelist()),45);self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),45)
    self.assertNotIn('pack.mcmeta',z.namelist())
if __name__=='__main__':unittest.main()
