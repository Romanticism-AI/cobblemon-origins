from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from review import export
class NativeBorderReview(unittest.TestCase):
 def test_exact_three_risks_existing_safe_choices(self):
  with TemporaryDirectory() as t:
   p=export(Path(t)/'review')
   self.assertEqual((p['historicalStudyCount'],p['borderContactStudies'],p['newRasterCount']),(90,3,0))
   self.assertEqual(sum(r['historicalOptionalFlatRoute'] for r in p['items']),2)
   self.assertTrue(all(r['oldBorderContact']==['right'] and r['selectedBorderContact']==[] for r in p['items']))
   self.assertFalse(p['runtimeChanged']);self.assertTrue(p['borderContactDoesNotProvePixelTruncation'])
if __name__=='__main__':unittest.main()
