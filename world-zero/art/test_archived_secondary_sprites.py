import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from archived_secondary_sprites import ITEMS, LABELS, LAYERS, draw, export


class ArchivedSecondary(TestCase):
    def test_exact_identity_and_distinct_native_silhouettes(self):
        self.assertEqual(set(ITEMS), {4020, 4021, 4022, 4025, 4026, 4027})
        self.assertEqual(set(ITEMS), set(LABELS))
        self.assertEqual(set(ITEMS), set(LAYERS))
        masks = {16: set(), 32: set()}
        for code in ITEMS:
            small, large = (draw(code, n) for n in (16, 32))
            self.assertNotEqual(small.resize((32, 32), Image.Resampling.NEAREST).tobytes(), large.tobytes())
            for im in (small, large):
                n = im.width
                alpha = im.getchannel("A")
                self.assertEqual(im.size, (n, n))
                self.assertEqual(set(alpha.getdata()), {0, 255})
                self.assertTrue(all(1 <= v <= n - 1 for v in alpha.getbbox()))
                masks[n].add(alpha.tobytes())
        self.assertEqual({n: len(v) for n, v in masks.items()}, {16: 6, 32: 6})

    def test_exact_optional_archive_without_routing(self):
        a, c = (os.environ.get(k) for k in ("ORIGINS_LEGACY_MODELS", "ORIGINS_LEGACY_CATALOG"))
        if not a or not c:
            self.skipTest("exact archive and catalog needed for old-pixel match")
        with TemporaryDirectory() as td:
            folder = Path(td)
            out, review = folder / "images.zip", folder / "review.png"
            export(Path(a), Path(c), out, review)
            with ZipFile(out) as z:
                self.assertEqual(set(z.namelist()), {"Proof.json"} | {
                    f"Sprites{n}/{i}.png" for n in (16, 32) for i in ITEMS})
                proof = json.loads(z.read("Proof.json"))
                self.assertFalse(proof["mountable"])
                self.assertFalse(proof["live_issuance_or_gameplay_attested"])
                self.assertEqual({int(k): v["cmd"] for k, v in proof["items"].items()},
                                 {i: 430000 + i for i in ITEMS})
            with Image.open(review) as plate:
                self.assertEqual(plate.format, "PNG")
