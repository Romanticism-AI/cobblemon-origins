import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from corrected_beldum_hover_geometry import build,voxel_ray,samples,h,E
class HoverGeometry(unittest.TestCase):
 def test_exact_receipt_and_separate_held_root(self):
  p=E/'Dec23-Beldum-Hover-Geometry-OFF.json';raw=p.read_bytes();self.assertEqual(h(raw),'cd104eb92d7522512715c1e1942830d8f8d5bbd5d194e37c462d23b6dff962f1')
  j=json.loads(raw);b,d=j['rows'];self.assertEqual((b['family'],b['level'],b['stockWalk'],b['landingAllowed'],len(b['airWitnessCells']),len(b['minimumBelowAirWitnessCells'])),('F034',10,False,False,163,81))
  self.assertEqual(d['family'],'F040');self.assertFalse(d['geometryCandidate']);self.assertFalse(j['nativePopulationApproved']);self.assertFalse(j['stage33AuthorityRepinned'])
 def test_conservative_voxel_boundary(self):
  self.assertTrue({(0,0,0),(0,1,0),(1,0,0),(1,1,0)}<=voxel_ray((.5,.5,.5),(1.5,1.5,.5)))
  self.assertEqual(len(samples((0,0,0),(1,0,0),4)),5)
 def test_archive_and_released_mod_exact_when_available(self):
  a=os.environ.get('ORIGINS_HOVER_ARCHIVE');m=os.environ.get('ORIGINS_COBBLEMON_JAR')
  if not a or not m:self.skipTest('external exact Anvil/Cobblemon input not available')
  self.assertEqual(json.loads(json.dumps(build(Path(a),Path(m)))),json.loads((E/'Dec23-Beldum-Hover-Geometry-OFF.json').read_bytes()))
  with TemporaryDirectory() as t:
   p=Path(t)/'tampered.zip';p.write_bytes(b'not exact')
   with self.assertRaises(ValueError):build(p,Path(m))
if __name__=='__main__':unittest.main()
