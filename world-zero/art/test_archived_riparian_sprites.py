from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import json
import os
from zipfile import ZipFile

from PIL import Image
from archived_riparian_sprites import LABEL, ROWS, export, pixel


class RiparianLegacy(TestCase):
    def test_four_original_scales_and_semantics(self):
        self.assertEqual(set(LABEL),set(ROWS))
        seen=set()
        for i in ROWS:
            im=pixel(i,16); big=pixel(i,32)
            self.assertEqual((im.size,big.size),((16,16),(32,32)))
            self.assertEqual(im.getchannel("A").getextrema(),(0,255))
            self.assertTrue(all(1<=v<=15 for v in im.getbbox()))
            self.assertNotEqual(im.resize((32,32),Image.Resampling.NEAREST).tobytes(),big.tobytes())
            seen.add(im.getchannel("A").tobytes())
        self.assertEqual(len(seen),4)

    def test_exact_owner_without_mount_or_item_changes(self):
        keys=[os.environ.get(k) for k in ("ORIGINS_LEGACY_MODELS","ORIGINS_LEGACY_CATALOG")]
        if not all(keys):self.skipTest("exact legacy pack and catalog required")
        a,c=map(Path,keys)
        with TemporaryDirectory() as d:
            p=Path(d)
            zipname=p/"assets.zip"
            export(a,c,zipname,p/"x.png")
            with ZipFile(zipname) as z:
                pr=json.loads(z.read("Proof.json"))
                self.assertFalse(pr["mountable"])
                self.assertFalse(pr["current_source_or_gameplay_attested"])
                self.assertEqual({int(k):v["legacy_cmd"] for k,v in pr["items"].items()},
                                 {i:430000+i for i in ROWS})
                self.assertEqual(set(z.namelist()),{"Proof.json",*[f"Editable{n}/{i}.png" for n in (16,32) for i in ROWS]})
