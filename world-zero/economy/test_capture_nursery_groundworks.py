"""Exact detached Anvil producer + independent raw/native route validation."""
import os,unittest,json
from pathlib import Path
from tempfile import TemporaryDirectory
from author_capture_nursery_infrastructure import build,GEOMETRY,h,WORLD
from verify_capture_nursery_groundworks import verify,CANDIDATE

class Groundworks(unittest.TestCase):
 def test_exact_native_source_regeneration(self):
  jar=os.getenv('ORIGINS_COBBLEMON_JAR');geo=os.getenv('ORIGINS_FINAL_PHYSICAL_GEOMETRY')
  if not jar or not geo:self.skipTest('exact jar + cb094 geometry required')
  base=Path(geo);raw=Path(jar).read_bytes();source=base.read_bytes()
  self.assertEqual(h(source),GEOMETRY)
  candidate,proof=build(raw,source)
  self.assertEqual(h(candidate),CANDIDATE)
  self.assertEqual((proof['additions'],proof['soilReplacements'],proof['physicalCopperNodes'],proof['emptyNativeCropSockets']),(26,35,3,61))
  self.assertEqual(proof,json.loads((WORLD/'qa/evidence/Dec22-Capture-Nursery-Groundworks-OFF.json').read_bytes()))
  with TemporaryDirectory() as tmp:
   dst=Path(tmp)/'groundworks.zip';dst.write_bytes(candidate);pr=Path(tmp)/'proof.json';pr.write_text(json.dumps(proof))
   result=verify(base,dst,pr,WORLD/'qa/evidence/Late-Three-Realm-Routes.json',global_routes=False)
   self.assertEqual((result['oldOccupiedExact'],result['exactSourceCourtProfessionGuards'],result['nativeApricornBlocksPlaced']),(21534,276,0))
   self.assertIsNone(result['preservedSignedDistances'])
  with self.assertRaises(ValueError):build(raw,source+b'x')
if __name__=='__main__':unittest.main()
