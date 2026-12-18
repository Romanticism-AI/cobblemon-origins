from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from PIL import Image
from ribshell_buckler import NS,KEY,PARTS,build,certify,export

class Ribshell(unittest.TestCase):
    def setUp(self):
        self.catalog=Path(os.environ['ORIGINS_STAGE_II_CATALOG'])
    def test_exact_sources_and_icon_alpha(self):
        files=build(self.catalog);p=json.loads(files['Art-Proof.json'])
        self.assertEqual((p['species_id'],p['species'],p['slot'],p['design_interaction']),('F016','Oshawott','Shield','Broad Reversal'))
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
        shell=[e for e in bb['elements'] if e['name'].endswith('lip') or e['name']=='Main belly']
        self.assertLess(max(e['to'][2]-e['from'][2] for e in shell),1.82)
        self.assertEqual(sum('raised bridge' in e['name'] for e in bb['elements']),2)
        for label in ('Left rib','Middle rib','Right rib'):self.assertEqual(sum(e['name'].startswith(label) for e in bb['elements']),5)
    def test_repeat_and_reject(self):
        with TemporaryDirectory() as td:
            d=Path(td);a=d/'one.zip';b=d/'two.zip'
            export(self.catalog,a);export(self.catalog,b);self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:self.assertIsNone(z.testzip())
            wrong=d/'bad';wrong.write_bytes(b'{}')
            with self.assertRaises(ValueError):certify(wrong)
            with self.assertRaises(FileExistsError):export(self.catalog,a)
