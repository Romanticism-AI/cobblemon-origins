from tempfile import TemporaryDirectory
from pathlib import Path
import json,unittest
from build_review import build,ID
class Review(unittest.TestCase):
 def test_exact_title_flat_retention_and_parity(self):
  with TemporaryDirectory() as td:
   root=Path(td)/'a';p=build(root);self.assertTrue(p['originalFlatChoiceRetained']);self.assertFalse(p['mounted']);self.assertFalse(p['customModelDataAssigned']);self.assertEqual(list(p['models']),[ID])
   d=root/'flockfork_sight';bb=json.loads((d/'flockfork_sight.bbmodel').read_text());game=json.loads((d/'flockfork_sight.json').read_text());self.assertEqual(bb['name'],'Flockfork Sight');self.assertEqual(bb['display'],game['display']);self.assertEqual(len(game['elements']),26)
   self.assertEqual(len({x['uuid'] for x in bb['elements']}),26)
   for x,y in zip(bb['elements'],game['elements'],strict=True):
    self.assertEqual(x['from'],y['from']);self.assertEqual(x['to'],y['to']);self.assertEqual(x['origin'],y['rotation']['origin']);self.assertEqual(x['rotation'][2],y['rotation']['angle'])
    for f in x['faces']:self.assertEqual(x['faces'][f]['uv'],[v*8 for v in y['faces'][f]['uv']])
   r=Path(td)/'b';self.assertEqual(p,build(r))
   for f in root.rglob('*'):
    if f.is_file():self.assertEqual(f.read_bytes(),(r/f.relative_to(root)).read_bytes())
if __name__=='__main__':unittest.main()
