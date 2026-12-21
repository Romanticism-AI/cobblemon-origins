import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review_profession import review,export
HERE=Path(__file__).parent
class ReviewTests(unittest.TestCase):
 def test_six_identities_and_review_only_choices(self):
  data,large,proof=review(HERE/'manual.json')
  self.assertEqual(len(data),6)
  self.assertEqual(len(proof['items']),8)
  self.assertEqual(large.size,(32,32))
  self.assertFalse(proof['priorPackReplaced'])
  self.assertTrue(all(not p['mountAuthorized'] for p in proof['items']))
  with TemporaryDirectory() as t:
   out=Path(t)/'review';export(HERE/'manual.json',out)
   self.assertEqual(len(list(out.glob('*.png'))),8)
 def test_tamper(self):
  for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0]['proof']['after'].update(sha256='0'*64),lambda v:v['retainedBetterSources'][0].update(name='Unknown')):
   with TemporaryDirectory() as t:
    p=Path(t)/'review.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
    with self.assertRaises(ValueError):review(p)
if __name__=='__main__':unittest.main()
