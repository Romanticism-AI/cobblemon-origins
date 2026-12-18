import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from archived_resource_node_sprites import IDENTITY, export, redraw


class ArchivedNodeArt(TestCase):
    def test_exact_shapes_and_separate_native_resolution(self):
        native_forms=set()
        for code in IDENTITY:
            small,big=redraw(code,16),redraw(code,32)
            self.assertEqual((small.size,big.size),((16,16),(32,32)))
            self.assertTrue(set(small.getchannel("A").tobytes())=={0,255})
            self.assertTrue(set(big.getchannel("A").tobytes())=={0,255})
            self.assertTrue(all(1<=v<=15 for v in small.getbbox()))
            self.assertNotEqual(small.resize((32,32),Image.Resampling.NEAREST).tobytes(),big.tobytes())
            native_forms.add(small.getchannel("A").tobytes())
        self.assertEqual(len(native_forms),5)

    def test_pinned_legacy_routes_only_and_reproduced_exact_pixels(self):
        archive,catalog=(os.environ.get(x) for x in ("ORIGINS_LEGACY_MODELS","ORIGINS_LEGACY_CATALOG"))
        if archive is None or catalog is None:
            self.skipTest("exact retained art and registry required")
        with TemporaryDirectory() as tmp:
            s=Path(tmp);a=s/"x.zip";b=s/"y.zip"
            for f in (a,b):
                export(Path(archive),Path(catalog),f,f.with_suffix(".png"))
            self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertEqual(a.with_suffix(".png").read_bytes(),b.with_suffix(".png").read_bytes())
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{"Proof.json",*[f"Sprites{n}/{k}.png" for k in IDENTITY for n in (16,32)]})
