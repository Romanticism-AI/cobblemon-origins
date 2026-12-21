import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from review_existing import compare,export
class ExistingChoice(unittest.TestCase):
 def test_exact_existing_only(self):
  images,proof=compare()
  self.assertEqual(0,proof['newRasterCount'])
  self.assertEqual([r['sourceChosen'] for r in proof['items']],['prior16','pixel studio','pixel studio'])
  self.assertTrue(all(r['mountAuthorized'] is False for r in proof['items']))
  with TemporaryDirectory() as t:
   out=Path(t)/'review';export(out)
   self.assertEqual(len(list(out.glob('*.png'))),3)
if __name__=='__main__':unittest.main()
