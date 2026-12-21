from pathlib import Path
from tempfile import TemporaryDirectory
from review import export,review
import json,unittest
HERE=Path(__file__).parent
class GatheringGuideReview(unittest.TestCase):
 def test_illustration_only(self):
    with TemporaryDirectory() as t:
     p=export(HERE/'manual.json',Path(t)/'out')
     self.assertFalse(p['actualParticleStateInferred']);self.assertFalse(p['hostBlockChanged']);self.assertFalse(p['runtimeChanged'])
     self.assertEqual(len(p['items']),2);self.assertEqual(len(p['retainedStormfern']),2)
 def test_tamper(self):
    for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0].update(state='available'),lambda v:v['studies'][0]['proof'].update(rgbaSHA256='0'*64)):
     with TemporaryDirectory() as t:
      p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
      with self.assertRaises(ValueError):review(p)
if __name__=='__main__':unittest.main()
