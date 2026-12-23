import json,os,unittest
from pathlib import Path
from corrected_dreepy_hover_geometry import build,E,h
P=E/'Dec23-Dreepy-Weatherhouse-Hover-Geometry-OFF.json'
class Dreepy(unittest.TestCase):
 def test_separate_sheltered_nonwalking_geometry(self):
  raw=P.read_bytes();self.assertEqual(h(raw),'cda7867b1c23259e561b27375d0c036932b0e78547d5f5d4f35037cd921ec539')
  j=json.loads(raw);r=j['row'];self.assertEqual((r['family'],r['level'],r['stockWalk'],r['landingAllowed']),('F040',10,False,False))
  self.assertEqual((r['sweptAirVoxelCount'],r['belowBodyClearanceVoxelCount'],r['sampledRayCount'],r['sampledShelterRoofCount'],len(r['actualRoofRaw'])),(57,28,69,69,13))
  self.assertTrue(all(c[0]<1768 for c in r['airWitnessCells']+r['minimumBelowAirWitnessCells']))
  self.assertEqual(r['otherDuskullBed'],[1773,133,-680]);self.assertFalse(j['nativePopulationApproved'])
 def test_external_exact_archive_rebuild(self):
  a=os.environ.get('ORIGINS_HOVER_ARCHIVE');m=os.environ.get('ORIGINS_COBBLEMON_JAR')
  if not a or not m:self.skipTest('external exact archive and released Cobblemon not available')
  self.assertEqual(json.loads(json.dumps(build(Path(a),Path(m)))),json.loads(P.read_bytes()))
if __name__=='__main__':unittest.main()
