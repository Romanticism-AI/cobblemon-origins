import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scan_axis_faces import scan,ray_interval
def cube(name,a,b,rot=0):
 return {'name':name,'from':a,'to':b,'origin':[3,3,3],'rotation':[0,0,rot]}
class AxisFaceScan(unittest.TestCase):
 def test_exposed_axis_face_and_rotated_blocker(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'a.bbmodel';a=cube('a',[4,2,2],[5,5,5]);b=cube('b',[4,3,3],[6,6,6])
   p.write_text(json.dumps({'name':'a','elements':[a,b]}));r=scan(Path(t));self.assertEqual(len(r['candidates']),1);self.assertEqual(r['candidates'][0]['axis'],'X')
   blocker=cube('blocker',[1,1,1],[3,6,7],22.5)
   p.write_text(json.dumps({'name':'a','elements':[a,b,blocker]}));r2=scan(Path(t))
   self.assertLess(sum(x['visibleSamples'] for x in r2['candidates']),r['candidates'][0]['visibleSamples'])
 def test_inverse_ray_slab(self):
  e=cube('rot',[2,2,2],[4,4,4],45)
  self.assertAlmostEqual(ray_interval(e,0,(3,3))[0],3-2**.5)
  self.assertAlmostEqual(ray_interval(e,0,(3,3))[1],3+2**.5)
  self.assertIsNone(ray_interval(e,0,(3,5)))
if __name__=='__main__':unittest.main()
