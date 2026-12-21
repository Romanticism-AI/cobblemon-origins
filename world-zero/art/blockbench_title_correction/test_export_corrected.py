import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export_corrected import export,roster
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class TitleTest(unittest.TestCase):
 def test_canonical_titles_and_archive_immutability(self):
  catalog=Path(os.environ['ORIGINS_ART_CATALOG']);before=roster(catalog)
  with TemporaryDirectory() as t:
   out=Path(t)/'corrected';proof=export(catalog,HERE/'manifest.json',out)
   self.assertEqual(69,proof['sourceExporters'])
   self.assertEqual((81,81,1632,9792,0),(proof['correctedProjects'],proof['exactJavaParityProjects'],proof['cuboids'],proof['faces'],proof['crossLabelUUIDCollisions']))
   for row in proof['items']:
    self.assertEqual(json.loads((out/row['file']).read_text())['name'],row['label'])
    self.assertTrue(row['onlyRootTitleChanged'])
   self.assertEqual(roster(catalog),before)
 def test_wrong_manifest(self):
  catalog=Path(os.environ['ORIGINS_ART_CATALOG'])
  with TemporaryDirectory() as t:
   p=Path(t)/'manifest.json';v=json.loads((HERE/'manifest.json').read_text());v['rows'][0]['label']='Wrong';p.write_text(json.dumps(v))
   with self.assertRaises(ValueError):export(catalog,p,Path(t)/'out')
if __name__=='__main__':unittest.main()
