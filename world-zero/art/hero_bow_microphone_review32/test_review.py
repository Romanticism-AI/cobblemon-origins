import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review import export,review
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II source required')
class HeroFormReview(unittest.TestCase):
 def test_three_exact_forms_and_common_scale_distinction(self):
    with TemporaryDirectory() as t:
        out=Path(t)/'review';p=export(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
        self.assertEqual(len(p['items']),3);self.assertFalse(p['mountAuthorized'])
        self.assertGreater(p['bowSilhouetteAlphaJaccard']['prior16'],.95)
        self.assertLess(p['bowSilhouetteAlphaJaccard']['newNearest16'],.5)
        self.assertTrue(all(r['native32Opaque']>250 for r in p['items']))
        self.assertTrue(all(r['visualHold'] for r in p['items']))
        self.assertEqual(len(list(out.glob('*.png'))),4)
 def test_tamper(self):
    for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0].update(name='Wrong Bow'),lambda v:v['studies'][0]['proof'].update(rgbaSHA256='0'*64)):
        with TemporaryDirectory() as t:
            p=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
            with self.assertRaises(ValueError):review(p,Path(os.environ['ORIGINS_ART_CATALOG']))
if __name__=='__main__':unittest.main()
