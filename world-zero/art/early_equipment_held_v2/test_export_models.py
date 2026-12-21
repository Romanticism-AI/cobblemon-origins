import base64
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest
from PIL import Image
from export_models import export, build, SIDES, png, EXPECTED
HERE=Path(__file__).parent
class ModelTest(unittest.TestCase):
    def test_geometry_and_uv(self):
        s=json.loads((HERE/'source.json').read_text())
        for row in s['studies']:
            model,bb,tex,icon,proof=build(row)
            self.assertEqual(bb['name'],row['name'])
            self.assertEqual(len(model['elements']),len(bb['elements']))
            self.assertEqual(base64.b64decode(bb['textures'][0]['source'].split(',')[1]),png(tex))
            self.assertEqual({x['uuid'] for x in bb['elements']},{x for g in bb['outliner'] for x in g['children']})
            self.assertEqual(bb['display'],model['display'])
            for a,b in zip(model['elements'],bb['elements'],strict=True):
                self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
                self.assertEqual(set(a['faces']),set(SIDES))
                for f in SIDES:
                    self.assertEqual(a['faces'][f]['uv'],[v/4 for v in b['faces'][f]['uv']])
                    self.assertTrue(all(0<=v<=16 for v in a['faces'][f]['uv']))
            self.assertEqual(len(proof['components']),EXPECTED[row['family']][3])
            self.assertFalse(proof['visualApproval'])
    def test_tamper(self):
        s=json.loads((HERE/'source.json').read_text())
        row=s['studies'][0]
        row['art']['sha256']='0'*64
        with self.assertRaises(ValueError):build(row)
        row=s['studies'][1];row['parts'].append(['Blocks opening','Test','iron',[7.5,13.4,7.6],[8.5,14,8.5]])
        with self.assertRaises(ValueError):build(row)
    @unittest.skipUnless(os.environ.get('ORIGINS_ART_CATALOG'),'exact Stage II source required')
    def test_exports(self):
        with TemporaryDirectory() as t:
            out=Path(t)/'review';export(HERE/'source.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
            self.assertEqual(len(list(out.glob('*.bbmodel'))),3)
            self.assertEqual(len(list(out.glob('*_inventory.png'))),3)
            self.assertFalse(list(out.rglob('pack.mcmeta')))
            p=json.loads((out/'Proof.json').read_text())
            self.assertFalse(p['mountAuthorized'])
            self.assertEqual(sum(x['cuboids'] for x in p['items']),56)
if __name__=='__main__':unittest.main()
