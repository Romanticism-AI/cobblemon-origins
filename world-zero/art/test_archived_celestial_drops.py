import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json
from PIL import Image

from archived_celestial_drops import ITEMS,draw,export


class CelestialArt(TestCase):
    def test_own_material_silhouettes(self):
        masks={16:set(),32:set()}
        for code in ITEMS:
            a,b=[draw(code,n) for n in (16,32)]
            self.assertNotEqual(a.tobytes(),b.resize((16,16),Image.Resampling.NEAREST).tobytes())
            for n,img in ((16,a),(32,b)):
                self.assertTrue(all(1<=bound<=n-1 for bound in img.getbbox()))
                self.assertEqual(set(img.getchannel('A').tobytes()),{0,255})
                masks[n].add(img.getchannel('A').tobytes())
        self.assertEqual({len(v) for v in masks.values()},{11})

    def test_exact_old_sample_and_repeat(self):
        keys=('ORIGINS_LEGACY_MODELS','ORIGINS_LEGACY_CATALOG')
        if not all(os.environ.get(k) for k in keys):self.skipTest('exact legacy fixture needed')
        old,catalog=[Path(os.environ[k]) for k in keys]
        with TemporaryDirectory() as td:
            out=Path(td)
            for i in ('one','two'):export(old,catalog,out/(i+'.zip'),out/i)
            self.assertEqual((out/'one.zip').read_bytes(),(out/'two.zip').read_bytes())
            with ZipFile(out/'one.zip') as z:
                self.assertEqual(len(z.namelist()),23)
                proof=json.loads(z.read('Proof.json'))
                self.assertFalse(proof['mountable'] or proof['gameplay_authority'])
                self.assertEqual({i['cmd'] for i in proof['items'].values()},{430000+x for x in ITEMS})
