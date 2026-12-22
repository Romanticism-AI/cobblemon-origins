import unittest,os,json
from pathlib import Path
from compose_capture_nursery_rimewood_review import build,h
from verify_capture_nursery_rimewood_combined import COMBINED,WORLD
class Composition(unittest.TestCase):
 def test_exact_disjoint_region_compose(self):
  paths=[os.getenv(v) for v in ('ORIGINS_FINAL_PHYSICAL_GEOMETRY','ORIGINS_RIMEWOOD_GEOMETRY','ORIGINS_NURSERY_GROUNDWORKS')]
  if not all(paths):self.skipTest('exact three geometry source paths required')
  raw=[Path(p).read_bytes() for p in paths];result,proof=build(*raw)
  self.assertEqual(h(result),COMBINED)
  self.assertEqual(proof,json.loads((WORLD/'qa/evidence/Dec22-Capture-Nursery-Rimewood-Combined-OFF.json').read_bytes()))
  self.assertEqual((proof['dryBlocks'],proof['waterSources'],proof['otherUnchangedRegions']),(49139745,113,52))
  self.assertFalse(proof['stage33AuthorityRepinned'])
  with self.assertRaises(ValueError):build(raw[0],raw[1]+b'x',raw[2])
if __name__=='__main__':unittest.main()
