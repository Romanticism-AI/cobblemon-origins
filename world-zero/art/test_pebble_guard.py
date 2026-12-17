import base64
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image
from pebble_guard import build, export


class PebbleGuardTest(unittest.TestCase):
    def test_exports_same_editable_geometry_and_uvs(self):
        model, java, png = build()
        self.assertEqual(model['meta']['model_format'], 'java_block')
        self.assertEqual(len(model['elements']), 29)
        self.assertEqual(model['display'], java['display'])
        outliner = [child for group in model['outliner'] for child in group['children']]
        self.assertCountEqual(outliner, [e['uuid'] for e in model['elements']])
        self.assertEqual(len(outliner), len(set(outliner)))
        self.assertEqual(len({e['name'] for e in model['elements']}), 29)
        for a, b in zip(model['elements'], java['elements'], strict=True):
            bounds = zip(a['from'],a['to'])
            self.assertTrue(all(0 <= lo < hi <= 16 for lo, hi in bounds))
            for key in ('from','to'):
                self.assertEqual(a[key], b[key])
            self.assertEqual(set(a['faces']), {'north','south','east','west','up','down'})
            for k,f in a['faces'].items():
                self.assertEqual((f['texture'], b['faces'][k]['texture']), (0, '#0'))
                self.assertEqual(f['uv'], [x*4 for x in b['faces'][k]['uv']])
                self.assertTrue(all(0 <= p <= 64 for p in f['uv']))
        embedded = model['textures'][0]['source'].split(',',1)[1]
        self.assertEqual(base64.b64decode(embedded, validate=True), png)
        im = Image.open(BytesIO(png))
        self.assertEqual(im.size, (64,64))
        self.assertGreater(len(im.getcolors()), 25)

    def test_texture_reference_resolves_and_export_is_deliberately_unmountable(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)/'output'
            export(root)
            expected = {'pebble_guard.bbmodel','assets/origins_geodude/models/item/pebble_guard.json',
                        'assets/origins_geodude/textures/item/pebble_guard.png'}
            self.assertEqual({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}, expected)
            path = next(root.rglob('*.json'))
            model = json.loads(path.read_text())
            for ref in model['textures'].values():
                ns, suffix = ref.split(':')
                reference = root / 'assets' / ns / 'textures' / (suffix+'.png')
                self.assertTrue(reference.is_file())
            with self.assertRaises(FileExistsError):
                export(root)

    def test_asymmetric_strata_and_hollow_grip_are_actual_geometry(self):
        model, _, _ = build()
        e = {p['name']:p for p in model['elements']}
        self.assertLess(e['Uncut stone foot']['to'][0]-e['Uncut stone foot']['from'][0], 4)
        self.assertGreater(e['Crown core']['to'][1], e['Hammered right shoulder']['to'][1]+4)
        self.assertLess(e['Lime seam 1 upper split']['from'][2], e['Prominent left front plane']['from'][2])
        self.assertGreater(e['Left raised leather loop']['from'][2], e['Board upper crossbar']['to'][2]+.5)


if __name__ == '__main__':
    unittest.main()
