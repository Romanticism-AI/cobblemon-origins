import base64
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image

from wraithsilk_mantle import build, export, ID, NS, SIDES

class TestMantle(unittest.TestCase):
    def test_exact_atlas_and_native_uv_agree(self):
        editor,model,atlas,sprite=build()
        self.assertEqual(editor['name'],'Wraithsilk Mantle')
        self.assertEqual(len(editor['elements']),38)
        self.assertEqual({x['uuid'] for x in editor['elements']},
                         {x for g in editor['outliner'] for x in g['children']})
        for a,b in zip(editor['elements'],model['elements'],strict=True):
            self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
            self.assertEqual(set(a['faces']),set(SIDES))
            self.assertTrue(all(0<=x<y<=16 for x,y in zip(a['from'],a['to'])))
            for face in SIDES:
                uv=a['faces'][face]['uv']
                self.assertTrue(all(0<=v<=64 for v in uv))
                self.assertEqual([v/4 for v in uv],b['faces'][face]['uv'])
                self.assertEqual(b['faces'][face]['texture'],'#membrane')
        self.assertEqual(base64.b64decode(editor['textures'][0]['source'].split(',')[1]),atlas)
        self.assertEqual(Image.open(BytesIO(atlas)).size,(64,64))
        pixels=Image.open(BytesIO(sprite))
        self.assertEqual(pixels.size,(32,32));self.assertEqual(pixels.mode,'RGBA')
        self.assertEqual(pixels.getpixel((0,0))[3],0)
        self.assertEqual(pixels.getpixel((10,12)),pixels.getpixel((21,12)))
        self.assertNotEqual(pixels.getpixel((10,12)),pixels.getpixel((15,13)))

    def test_garment_openings_and_unregistered_asset_tree(self):
        editor,model,_,_=build()
        for midpoint in ((8,14,7),(8,10,7),(8,8,8),(8,13,4),(7.6,11,6)):
            self.assertFalse(any(all(a<x<b for a,x,b in zip(x['from'],midpoint,x['to']))
                                 for x in editor['elements']))
        self.assertEqual(set(model['display']),{'fixed','ground','gui'})
        with TemporaryDirectory() as d:
            target=Path(d)/'new';export(target)
            names={p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file()}
            self.assertEqual(names,{ID+'.bbmodel',ID+'_sprite_32.png',f'assets/{NS}/models/item/{ID}.json',
                                    f'assets/{NS}/textures/item/{ID}.png'})
            model=json.loads((target/f'assets/{NS}/models/item/{ID}.json').read_text())
            self.assertNotIn('overrides',model);self.assertNotIn('parent',model)

if __name__=='__main__':
    unittest.main()
