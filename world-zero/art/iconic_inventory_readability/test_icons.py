import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review_icons import compare,export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class IconTest(unittest.TestCase):
 def test_exact_and_unbound(self):
  c=Path(os.environ['ORIGINS_ART_CATALOG'])
  old,new,p=compare(HERE/'manual.json',c)
  self.assertEqual(len(old),5);self.assertEqual(len(new),5)
  self.assertFalse(p['priorPackReplaced'])
  self.assertEqual(sum(r['scope'].startswith('new') for r in p['items']),3)
  self.assertTrue(all(r['visualHold'] and not r['mountAuthorized'] for r in p['items']))
  with TemporaryDirectory() as t:
   out=Path(t)/'review';export(HERE/'manual.json',c,out)
   self.assertEqual(len(list(out.glob('*.png'))),5)
 def test_tamper(self):
  c=Path(os.environ['ORIGINS_ART_CATALOG'])
  for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0]['proof'].update(sha256='0'*64),lambda v:v['studies'][0].update(name='Other')):
   with TemporaryDirectory() as t:
    p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
    with self.assertRaises(ValueError):compare(p,c)
if __name__=='__main__':unittest.main()
