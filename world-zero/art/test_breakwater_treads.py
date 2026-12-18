from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from PIL import Image
from breakwater_treads import NS,KEY,PARTS,build,certify,export

class Breakwater(unittest.TestCase):
    def setUp(self):
        self.catalog=Path(os.environ['ORIGINS_STAGE_II_CATALOG'])
    def test_exact_sources_and_icon_alpha(self):
        files=build(self.catalog);p=json.loads(files['Art-Proof.json'])
        self.assertEqual((p['species_id'],p['species'],p['slot'],p['design_interaction']),('F017','Piplup','Feet','Shore Brake'))
        self.assertFalse(p['active']);self.assertIsNone(p['binding'])
        for k,h in p['all_export_sha256'].items():self.assertEqual(sha256(files[k]).hexdigest(),h)
        self.assertFalse(any('minecraft/' in k or k.endswith('mcmeta') for k in files))
        images=[Image.open(BytesIO(files[f'icons/{KEY}_{n}.png'])).convert('RGBA') for n in (16,32)]
        for n,x in zip((16,32),images):
            self.assertEqual(x.size,(n,n));self.assertEqual(set(x.getchannel('A').tobytes()),{0,255})
            a,b,c,d=x.getbbox();self.assertGreaterEqual(min(a,b,n-c,n-d),1)
        self.assertNotEqual(images[0].tobytes(),images[1].resize((16,16),Image.Resampling.NEAREST).tobytes())
    def test_editor_and_game_uv_are_exactly_identical(self):
        f=build(self.catalog);bb=json.loads(f[KEY+'.bbmodel']);m=json.loads(f[f'assets/{NS}/models/item/{KEY}.json'])
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',')[1]),f[f'assets/{NS}/textures/item/{KEY}.png'])
        self.assertEqual(len(bb['elements']),len(PARTS));self.assertEqual(len(m['elements']),len(PARTS))
        self.assertEqual(bb['display'],m['display'])
        self.assertEqual(len({e['uuid'] for e in bb['elements']}),len(PARTS))
        for e,g in zip(bb['elements'],m['elements']):
            for k in ('from','to'):self.assertEqual(e[k],g[k])
            for k,face in e['faces'].items():
                self.assertEqual([round(x/4,6) for x in face['uv']],g['faces'][k]['uv'])
                self.assertTrue(all(0<v<16 for v in g['faces'][k]['uv']))
        left=[e for e in bb['elements'] if e['name'].startswith('Left ·')]
        right=[e for e in bb['elements'] if e['name'].startswith('Right ·')]
        self.assertEqual(len(left),len(right))
        for a,b in zip(left,right):
            self.assertAlmostEqual(16-a['from'][0],b['to'][0])
            self.assertAlmostEqual(16-a['to'][0],b['from'][0])
            self.assertAlmostEqual(a['to'][2]+.68,b['to'][2])
            self.assertEqual(a['from'][1],b['from'][1])
        for elements in (left,right):
            contacts=[x for x in elements if 'lug' in x['name']]
            self.assertEqual(len(contacts),7)
            self.assertTrue(all(3.6<=x['from'][1]<4.0 for x in contacts))
            x,z=((4.25,8.95) if elements is left else (11.75,9.63))
            self.assertFalse(any(e['from'][0]<x<e['to'][0] and e['from'][2]<z<e['to'][2]
                                 and e['from'][1]<8<e['to'][1] for e in elements))
    def test_repeat_and_reject(self):
        with TemporaryDirectory() as td:
            d=Path(td);a=d/'one.zip';b=d/'two.zip'
            export(self.catalog,a);export(self.catalog,b);self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:self.assertIsNone(z.testzip())
            wrong=d/'bad';wrong.write_bytes(b'{}')
            with self.assertRaises(ValueError):certify(wrong)
            with self.assertRaises(FileExistsError):export(self.catalog,a)
