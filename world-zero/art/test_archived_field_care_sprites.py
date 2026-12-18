from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import os
from PIL import Image

from archived_field_care_sprites import ITEMS, draw, export


class FieldCareSprites(TestCase):
    def test_each_separate_draw_has_own_silhouette(self):
        masks = {16:set(),32:set()}
        for code in ITEMS:
            small, large = (draw(code,n) for n in (16,32))
            self.assertNotEqual(large.resize((16,16),Image.Resampling.NEAREST).tobytes(),small.tobytes())
            for n,im in ((16,small),(32,large)):
                alpha=im.getchannel('A')
                self.assertEqual(set(alpha.tobytes()),{0,255})
                self.assertTrue(all(1<=v<=n-1 for v in alpha.getbbox()))
                masks[n].add(alpha.tobytes())
        self.assertEqual([len(group) for group in masks.values()],[7,7])

    def test_historical_id_and_source_only(self):
        archive,catalog=(os.environ.get(k) for k in ('ORIGINS_LEGACY_MODELS','ORIGINS_LEGACY_CATALOG'))
        if not archive or not catalog:self.skipTest('pinned historical fixtures')
        with TemporaryDirectory() as name:
            folder=Path(name)
            out,plate=folder/'assets.zip',folder/'comparison.png'
            export(Path(archive),Path(catalog),out,plate)
            with ZipFile(out) as z:
                self.assertEqual(set(z.namelist()),{'Proof.json'}|{f'Native{n}/{i}.png' for n in (16,32) for i in ITEMS})
                receipt=json.loads(z.read('Proof.json'))
                self.assertFalse(receipt['mountable'] or receipt['runtime_changed'])
                self.assertEqual({int(k):v['cmd'] for k,v in receipt['items'].items()},{i:430000+i for i in ITEMS})
                for k in receipt['items']:
                    with Image.open(BytesIO(z.read(f'Native16/{k}.png'))) as im:
                        self.assertEqual(im.size,(16,16))
