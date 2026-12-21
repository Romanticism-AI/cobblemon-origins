from pathlib import Path
from tempfile import TemporaryDirectory
import json,unittest
from export_review import export
HERE=Path(__file__).parent
class ContextTextureReview(unittest.TestCase):
 def test_only_texture_and_no_activation(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(HERE/'manual.json',out)
   self.assertTrue(all(r['onlyAtlasAndSeparateNamespaceChanged'] and r['allGeometryUVDisplayUnchanged'] for r in p['items']))
   self.assertEqual([r['cuboids'] for r in p['items']],[3,2]);self.assertFalse(p['runtimeChanged']);self.assertFalse(p['placementProved'])
 def test_tamper(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad';v=json.loads((HERE/'manual.json').read_text());v['palette']['1']='ffffff';p.write_text(json.dumps(v))
   with self.assertRaises(ValueError):export(p,Path(t)/'out')
if __name__=='__main__':unittest.main()
