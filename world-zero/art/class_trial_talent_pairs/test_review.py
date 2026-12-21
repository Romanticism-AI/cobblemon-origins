import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review import review,export
HERE=Path(__file__).parent
class TalentArt(unittest.TestCase):
 def test_exact_trial_names_not_approval(self):
    images,p=review(HERE/'manual.json')
    self.assertEqual(len(images),12)
    self.assertEqual(sum(r['scope']=='new hand16' for r in p['items']),10)
    self.assertFalse(p['canonicalTreeApproval'])
    self.assertEqual(sum(r['reservedPrivateRole'] for r in p['items']),2)
    with TemporaryDirectory() as t:
        out=Path(t)/'review';export(HERE/'manual.json',out)
        self.assertEqual(len(list(out.glob('*.png'))),13)
 def test_tamper(self):
    for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0].update(name='Invented Talent'),lambda v:v['studies'][0].update(sha256='0'*64)):
        with TemporaryDirectory() as t:
            p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
            with self.assertRaises(ValueError):review(p)
if __name__=='__main__':unittest.main()
