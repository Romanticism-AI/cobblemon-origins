from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,unittest
import audit as a
class Coverage(unittest.TestCase):
 def test_bad_index_refusal(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad.json';p.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact inactive'):a.run(p)
 @unittest.skipUnless(os.getenv('ORIGINS_BASIC_INDEX'),'exact basic index required')
 def test_complete_126_20_and_determinism(self):
  i=Path(os.environ['ORIGINS_BASIC_INDEX'])
  with TemporaryDirectory() as t:
   x=Path(t)/'x.zip';y=Path(t)/'y.zip';p=a.run(i,x);q=a.run(i,y)
   self.assertEqual(p,q);self.assertEqual(x.read_bytes(),y.read_bytes())
   self.assertEqual(p['iconCount'],126);self.assertEqual(p['heldModelCount'],20)
   self.assertEqual(p['hunterRogueCoverage'],18);self.assertEqual(len(p['missingRoleHeldModelDrafts']),25)
   self.assertEqual(p['selectorCount'],0);self.assertFalse(p['mounted'])
   with ZipFile(x) as z:
    self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),126)
    self.assertNotIn('pack.mcmeta',z.namelist())
if __name__=='__main__':unittest.main()
