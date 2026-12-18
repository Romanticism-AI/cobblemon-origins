import base64
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image

from nightglass_visor import build, export, ID, NS, SIDES, PARTS

class TestVisor(unittest.TestCase):
    def test_uv_atlas_and_editable_item_match(self):
        bb,m,atlas,icon=build()
        self.assertEqual(bb['name'],'Nightglass Visor')
        self.assertEqual(len(bb['elements']),len(PARTS))
        self.assertEqual(len(m['elements']),len(PARTS))
        self.assertEqual({x['uuid'] for x in bb['elements']},
                         {x for g in bb['outliner'] for x in g['children']})
        for a,b in zip(bb['elements'],m['elements'],strict=True):
            self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
            self.assertEqual(set(a['faces']),set(SIDES))
            self.assertTrue(all(0<=x<y<=16 for x,y in zip(a['from'],a['to'])))
            for face in SIDES:
                uv=a['faces'][face]['uv']
                self.assertTrue(all(0<=v<=64 for v in uv))
                self.assertEqual([v/4 for v in uv],b['faces'][face]['uv'])
                self.assertEqual(b['faces'][face]['texture'],'#visor')
        self.assertEqual(base64.b64decode(bb['textures'][0]['source'].split(',')[1]),atlas)
        self.assertEqual(Image.open(BytesIO(atlas)).size,(64,64))
        lens=Image.open(BytesIO(icon))
        self.assertEqual(lens.size,(32,32));self.assertEqual(lens.mode,'RGBA')
        self.assertEqual(lens.getpixel((0,0))[3],0)
        self.assertGreaterEqual(len({lens.getpixel((x,y)) for x in range(32) for y in range(32)}),13)
        # Both independent ruby lens shapes remain visible at native icon size.
        self.assertEqual(lens.getpixel((10,15)),lens.getpixel((23,15)))
        self.assertNotEqual(lens.getpixel((10,15)),lens.getpixel((16,16)))

    def test_stepped_optics_leave_an_open_nose_and_contoured_low_edge(self):
        def volume(p):
            return any(all(a<=v<b for v,a,b in zip(p,part[3],part[4])) for part in PARTS)
        self.assertTrue(volume((5,7.35,4.1)))
        self.assertTrue(volume((11,7.35,4.1)))
        self.assertFalse(volume((3.4,7.35,4.1)))
        self.assertFalse(volume((12.6,7.35,4.1)))
        self.assertFalse(volume((8,8.3,4.1)))

    def test_hollow_strap_and_unbound_export(self):
        bb,model,_,_=build()
        for midpoint in ((8,9.8,9),(4,9.7,8),(11,9.7,8),(8,7,8)):
            self.assertFalse(any(all(a<x<b for a,x,b in zip(x['from'],midpoint,x['to']))
                                 for x in bb['elements']))
        self.assertEqual(set(model['display']),{'fixed','ground','gui'})
        with TemporaryDirectory() as d:
            target=Path(d)/'new'
            export(target)
            names={p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file()}
            self.assertEqual(names,{ID+'.bbmodel',ID+'_sprite_32.png',f'assets/{NS}/models/item/{ID}.json',
                                    f'assets/{NS}/textures/item/{ID}.png'})
            model=json.loads((target/f'assets/{NS}/models/item/{ID}.json').read_text())
            self.assertNotIn('overrides',model)
            self.assertNotIn('parent',model)

if __name__=='__main__':
    unittest.main()
