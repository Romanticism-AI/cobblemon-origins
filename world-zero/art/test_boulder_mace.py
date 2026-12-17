import base64
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image

from boulder_mace import build, export, ID, NS, SIDES


class MaceArtTest(unittest.TestCase):
    def test_exact_editable_and_native_geometry_and_face_uvs(self):
        bb, model, atlas, icon = build()
        parts=bb['elements']
        self.assertEqual(bb['name'],'Boulder Mace')
        self.assertEqual(len(parts),30)
        self.assertEqual(set(x['uuid'] for x in parts),
                         {u for group in bb['outliner'] for u in group['children']})
        for a,b in zip(parts,model['elements'],strict=True):
            self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
            self.assertTrue(all(-16<=x<y<=32 for x,y in zip(a['from'],a['to'])))
            self.assertEqual(set(a['faces']),set(SIDES))
            for face in SIDES:
                u=a['faces'][face]['uv']
                self.assertTrue(all(0<=v<=64 for v in u))
                self.assertEqual([v/4 for v in u],b['faces'][face]['uv'])
                self.assertEqual(b['faces'][face]['texture'],'#stone')
        self.assertEqual(bb['display'],model['display'])
        self.assertEqual(base64.b64decode(bb['textures'][0]['source'].split(',')[1]),atlas)
        self.assertEqual(Image.open(BytesIO(atlas)).size,(64,64))
        sprite=Image.open(BytesIO(icon))
        self.assertEqual(sprite.size,(32,32)); self.assertEqual(sprite.mode,'RGBA')
        self.assertEqual(sprite.getpixel((0,0))[3],0)
        self.assertGreater(len(set(sprite.getpixel((x,y)) for x in range(32) for y in range(32))),15)
        # The silhouette occupies both a compact elevated head and a separate narrow grip.
        self.assertGreater(sum(sprite.getpixel((x,11))[3]>0 for x in range(32)),16)
        self.assertLessEqual(sum(sprite.getpixel((x,25))[3]>0 for x in range(32)),10)

    def test_export_only_unbound_assets(self):
        with TemporaryDirectory() as d:
            out=Path(d)/'new'
            export(out)
            paths={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()}
            self.assertEqual(paths,{ID+'.bbmodel',ID+'_sprite_32.png',f'assets/{NS}/models/item/{ID}.json',
                                    f'assets/{NS}/textures/item/{ID}.png'})
            model=json.loads((out/f'assets/{NS}/models/item/{ID}.json').read_text())
            self.assertNotIn('overrides',model)
            self.assertNotIn('parent',model)
            self.assertEqual(model['textures']['stone'],f'{NS}:item/{ID}')

if __name__=='__main__':
    unittest.main()
