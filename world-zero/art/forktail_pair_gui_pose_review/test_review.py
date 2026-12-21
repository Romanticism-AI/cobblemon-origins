import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export_review import export
class PoseTest(unittest.TestCase):
 def test_exact_single_field_projection(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';proof=export(out)
   self.assertTrue(proof['allOtherFieldsUnchanged'])
   self.assertTrue(all(r['xyBounds'][1]<0 for r in proof['priorProjection']))
   self.assertTrue(all(r['xyBounds'][1]>=1 and r['xyBounds'][3]<=15 for r in proof['correctedProjection']))
   self.assertEqual(json.loads((out/'Forktail-Knives-Pair.bbmodel').read_text())['name'],'Forktail Knives')
   self.assertEqual(len(list(out.rglob('*.bbmodel'))),1)
   self.assertFalse(list(out.rglob('pack.mcmeta')))
if __name__=='__main__':unittest.main()
