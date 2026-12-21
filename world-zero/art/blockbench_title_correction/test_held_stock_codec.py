from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from verify_held_equipment_stock_codec import MODELS,roster
class HeldModelStockCodecScope(unittest.TestCase):
 def test_exact_roster_cannot_be_filled_by_duplicate_or_approximation(self):
  self.assertEqual((len(MODELS),sum(MODELS.values())),(22,475))
  with self.assertRaises(ValueError):roster([])
  with TemporaryDirectory() as t:
   p=Path(t)/'wrong.json';p.write_text('{"elements":[]}')
   with self.assertRaises(ValueError):roster([p]*22)
if __name__=='__main__':unittest.main()
