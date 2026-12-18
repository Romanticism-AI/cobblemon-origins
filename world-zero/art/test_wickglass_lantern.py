from base64 import b64decode
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import os
from PIL import Image

from wickglass_lantern import PARTS,build,export,icons


class Wickglass(TestCase):
    def test_matching_blockbench_mesh_and_uv(self):
        atlas,model,bb=build()
        self.assertEqual(len(model['elements']),len(bb['elements']))
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',',1)[1]),atlas)
        self.assertEqual(len({p['uuid'] for p in bb['elements']}),len(PARTS))
        self.assertEqual({q for g in bb['outliner'] for q in g['children']},
                         {x['uuid'] for x in bb['elements']})
        for game,editor in zip(model['elements'],bb['elements'],strict=True):
            self.assertEqual((game['from'],game['to']),(editor['from'],editor['to']))
            self.assertTrue(all(0<=a<b<=32 for a,b in zip(game['from'],game['to'])))
            for face,canvas in game['faces'].items():
                self.assertEqual(tuple(u*4 for u in canvas['uv']),tuple(editor['faces'][face]['uv']))
        # The handle grip is real and the center opening visually reads as air.
        self.assertFalse(any(all(low<x<high for low,x,high in zip(a,(8,14.5,8),b))
                             for _,_,_,a,b in PARTS))
        io16, io32 = (Image.open(BytesIO(icons(n))) for n in (16,32))
        for i,n in ((io16,16),(io32,32)):
            self.assertEqual(i.size,(n,n))
            alpha=i.getchannel('A')
            self.assertEqual(set(alpha.tobytes()),{0,255})
            self.assertTrue(all(1<=v<=n-1 for v in alpha.getbbox()))
        self.assertNotEqual(io16.resize((32,32),Image.Resampling.NEAREST).tobytes(),io32.tobytes())

    def test_require_exact_catalog_and_rebuild(self):
        raw=os.environ.get('ORIGINS_WICKGLASS_CATALOG')
        if not raw:self.skipTest('requires exact Stage II source')
        with TemporaryDirectory() as name:
            i=Path(name)
            one,two=i/'1.zip',i/'2.zip'
            proof=export(Path(raw),one)
            export(Path(raw),two)
            self.assertEqual(one.read_bytes(),two.read_bytes())
            self.assertTrue(proof['purely_artistic'])
            self.assertFalse(proof['item_issued'] or proof['native_visual_verified'] or proof['mounted'])
            bad=i/'wrong.json';bad.write_text('{}')
            with self.assertRaises(ValueError):export(bad,i/'bad.zip')
