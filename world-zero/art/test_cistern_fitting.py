from base64 import b64decode
from io import BytesIO
from itertools import combinations
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image
from cistern_fitting import CMD, FACES, KEY, NS, PARTS, assets, export

WORLD = Path(os.environ.get('ORIGINS_WORLD_ZERO',Path(__file__).resolve().parents[1]))


class CisternFittingTests(unittest.TestCase):
    def test_editable_texture_matches_java_surface(self):
        a = assets()
        paths = f'assets/{NS}'
        bb = a[KEY+'.bbmodel']
        model = a[f'{paths}/models/item/{KEY}.json']
        atlas = a[f'{paths}/textures/item/{KEY}.png']
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',')[1]),atlas)
        self.assertEqual({x['uuid'] for x in bb['elements']},
                         {uid for group in bb['outliner'] for uid in group['children']})
        self.assertEqual(len(bb['elements']),len(model['elements']))
        for e,b in zip(bb['elements'],model['elements']):
            for axis in range(3):
                self.assertTrue(0<=e['from'][axis]<e['to'][axis]<=16)
            self.assertEqual((e['from'],e['to']),(b['from'],b['to']))
            for f in FACES:
                self.assertEqual([u/4 for u in e['faces'][f]['uv']],b['faces'][f]['uv'])
                self.assertEqual(b['faces'][f]['texture'],'#0')
        self.assertEqual(bb['display'],model['display'])
        self.assertEqual(Image.open(BytesIO(atlas)).size,(64,64))

    def test_no_stacking_faces_or_filled_aperture(self):
        for a,b in combinations(PARTS,2):
            if all(min(x,y)>max(z,t) for x,y,z,t in zip(a[4],b[4],a[3],b[3])):
                self.assertFalse(any(u==v for s,t in ((a[3],b[3]),(a[4],b[4]))
                                     for u,v in zip(s,t)),(a[0],b[0]))
        for x,y in ((7,8),(9,8),(11,8),(13,8)):
            self.assertFalse(any(a[0]<=x<b[0] and a[1]<=y<b[1] for _,_,_,a,b in PARTS))

    def test_native_icon_and_reproducible_no_mount_candidate(self):
        with tempfile.TemporaryDirectory() as home:
            a,b=(Path(home)/p for p in ('a.zip','b.zip'))
            proof=export(WORLD,a)
            export(WORLD,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertEqual(proof['cmd'],CMD)
            self.assertEqual([p['quality'] for p in proof['aliases']],[1,2,3])
            self.assertFalse(proof['production_mount'])
            with ZipFile(a) as z:
                self.assertFalse(any(p=='pack.mcmeta' or p.startswith(('assets/minecraft/','data/'))
                                     for p in z.namelist()))
                self.assertEqual(json.loads(z.read('Art-Candidate-Proof.json')),proof)
                im=Image.open(BytesIO(z.read(f'assets/{NS}/textures/item/{KEY}_icon.png')))
                self.assertEqual((im.size,im.mode),((32,32),'RGBA'))
                self.assertEqual(im.getpixel((20,17))[3],0)
                self.assertGreater(sum(1 for alpha in im.tobytes()[3::4] if alpha),180)


if __name__=='__main__':
    unittest.main()
