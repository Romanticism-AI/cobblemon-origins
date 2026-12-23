import json,os,unittest
from pathlib import Path
from corrected_dreepy_hover_geometry_v2 import build,E,h
P=E/'Dec23-Dreepy-Weatherhouse-Hover-Geometry-V2-OFF.json'
class V2(unittest.TestCase):
 def test_stronger_closed_air_and_continuous_roof(self):
  raw=P.read_bytes();self.assertEqual(h(raw),'ec5c4e262e45c731f8e01b898f5d593b659faa836336643b4090e53c89bb50cc');j=json.loads(raw);r=j['row']
  self.assertEqual((r['exactRationalSweptAirVoxelCount'],r['exactRationalBelowAirCount'],r['runtimeConservativeRectangularSweepCount'],r['sweptAirVoxelCount'],r['belowBodyClearanceVoxelCount']),(73,32,49,83,37))
  self.assertEqual((r['sampledRayCount'],r['sampledShelterRoofCount'],len(r['actualRoofRaw'])),(68,68,14))
  self.assertEqual(r['waypoints'][2],[1760.5,135.5,-677.5]);self.assertFalse(j['nativePopulationApproved']);self.assertFalse(r['landingAllowed'])
 def test_exact_external_rebuild(self):
  a=os.environ.get('ORIGINS_HOVER_ARCHIVE');m=os.environ.get('ORIGINS_COBBLEMON_JAR')
  if not a or not m:self.skipTest('external exact archive and released Cobblemon not available')
  self.assertEqual(json.loads(json.dumps(build(Path(a),Path(m)))),json.loads(P.read_bytes()))
if __name__=='__main__':unittest.main()
