import os,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review import export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II source')
class BondGlyphReview(unittest.TestCase):
 def test_exact_names_and_no_slot_assignment(self):
    with TemporaryDirectory() as t:
        out=Path(t)/'review';export(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
        p=json.loads((out/'Proof.json').read_text())
        self.assertEqual(len(p['items']),10);self.assertEqual(len(list(out.glob('*.png'))),11)
        self.assertFalse(p['slotOrEffectClaimed'])
        self.assertEqual(sum(x['kind']=='active' for x in p['items']),5)
        self.assertEqual(sum(x['kind']=='passive' and x['authority']=='agent_reviewed' for x in p['items']),5)
        self.assertTrue(all(not x['runtimeBinding'] and not x['visualApproval'] for x in p['items']))
 def test_tamper(self):
    for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0].update(name='Other Move'),lambda v:v['studies'][0]['proof'].update(rgbaSHA256='0'*64)):
        with TemporaryDirectory() as t:
            p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
            with self.assertRaises(ValueError):export(p,Path(os.environ['ORIGINS_ART_CATALOG']),Path(t)/'out')
if __name__=='__main__':unittest.main()
