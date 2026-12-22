from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from PIL import Image
from io import BytesIO
import export as e

class Review(unittest.TestCase):
    def test_exact_identity(self):
        e.identity()
        self.assertEqual(e.IDS['stormkeeper_shears']['cmd'],423230)
        self.assertEqual(e.IDS['rootweave_shears']['cmd'],423274)
        self.assertIn('owner:$(owner)',e.IDS['rootweave_shears']['marker'])

    def test_manual_native(self):
        data=json.loads((e.HERE/'manual.json').read_text())['studies']
        art={f"{s['key']}_{s['size']}":e.paint(s) for s in data}
        self.assertEqual(set(art),set(e.DECISIONS))
        for im in art.values():
            self.assertIn(im.size,((16,16),(32,32)))
            histogram=im.getchannel('A').histogram()
            self.assertEqual(sum(histogram[1:255]),0)
        a=art['rootweave_shears_16'];b=art['rootweave_shears_32']
        self.assertNotEqual(a.resize((32,32),Image.Resampling.NEAREST).tobytes(),b.tobytes())
        with self.assertRaises(ValueError):e.paint(dict(data[0],runs=[[0,1,'ooo']]))
        self.assertEqual(e.old32().size,(32,32))

    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT'),'exact pinned client required')
    def test_deterministic_review_not_pack(self):
        client=Path(os.environ['ORIGINS_STOCK_CLIENT'])
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);paths=[p/'a.zip',p/'a.png',p/'ao.png'];other=[p/'b.zip',p/'b.png',p/'bo.png']
            proof=e.export(client,*paths);e.export(client,*other)
            for a,b in zip(paths,other):self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertFalse(proof['selectorChanged']);self.assertFalse(proof['issuedOrActivated'])
            with ZipFile(paths[0]) as z:
                self.assertEqual(set(z.namelist()),{'Manual.json','Review-Only.json'}|{f'Sprites/{k}.png' for k in e.DECISIONS})
                for k,v in proof['art'].items():
                    raw=z.read(f'Sprites/{k}.png');self.assertEqual(sha256(raw).hexdigest(),v['spriteSHA256'])
                    self.assertEqual(list(Image.open(BytesIO(raw)).size),v['size'])
            with self.assertRaisesRegex(ValueError,'overwrite'):e.export(client,*paths)

if __name__=='__main__':unittest.main()
