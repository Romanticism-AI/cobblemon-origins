from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json
import os
from PIL import Image
from archived_final_materials import ITEMS,draw,export


class FinalMaterialArt(TestCase):
    def test_thirteen_distinct_per_size_and_margin(self):
        masks={16:set(),32:set()}
        for code in ITEMS:
            low,high=draw(code,16),draw(code,32)
            self.assertNotEqual(low.tobytes(),high.resize((16,16),Image.Resampling.NEAREST).tobytes())
            for n,im in ((16,low),(32,high)):
                alpha=im.getchannel('A')
                self.assertEqual(set(alpha.tobytes()),{0,255})
                self.assertTrue(all(1<=v<=n-1 for v in alpha.getbbox()))
                masks[n].add(alpha.tobytes())
        self.assertEqual({len(m) for m in masks.values()},{13})

    def test_exact_predecessors_no_runtime_and_repeat(self):
        keys=('ORIGINS_LEGACY_MODELS','ORIGINS_LEGACY_CATALOG')
        if not all(os.environ.get(k) for k in keys):self.skipTest('retained exact historic references required')
        a,c=[Path(os.environ[k]) for k in keys]
        with TemporaryDirectory() as td:
            d=Path(td)
            for edition in ('a','b'):export(a,c,d/(edition+'.zip'),d/edition)
            self.assertEqual((d/'a.zip').read_bytes(),(d/'b.zip').read_bytes())
            with ZipFile(d/'a.zip') as z:
                self.assertEqual(len(z.namelist()),2*len(ITEMS)+1)
                data=json.loads(z.read('Proof.json'))
                self.assertFalse(data['mountable'] or data['gameplay_authority'])
                self.assertEqual({r['cmd'] for r in data['items'].values()},{430000+i for i in ITEMS})
