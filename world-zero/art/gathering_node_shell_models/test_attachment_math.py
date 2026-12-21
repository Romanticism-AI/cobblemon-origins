from pathlib import Path
import unittest
from attachment_math import evaluate
HERE=Path(__file__).parent
class AttachmentTargetMath(unittest.TestCase):
 def test_exact_faces_and_coverage_only(self):
  p=evaluate(HERE/'manual.json')
  self.assertEqual(len(p['items']),6);self.assertEqual(len([s for i in p['items'] for s in i['states']]),12)
  self.assertFalse(p['nativeDisplayTransformProved']);self.assertFalse(p['collisionChanged'])
  for i in p['items']:
    self.assertEqual([f-h for h,f in zip(i['host'],i['feet'])],i['positiveArtworkZ'])
    self.assertEqual(i['bodyMarginPerFace'],.004)
    self.assertTrue(all(s['minimumAxialDistanceToAdjacentStanceCenter']>.43 for s in i['states']))
if __name__=='__main__':unittest.main()
