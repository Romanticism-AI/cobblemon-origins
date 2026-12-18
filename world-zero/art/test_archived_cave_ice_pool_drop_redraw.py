import json,os
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from zipfile import ZipFile
from PIL import Image
from archived_cave_ice_pool_drop_redraw import IDENTITIES,NS,draw,export,historic
from issued_material_sprite_batch import audit

SOURCE=os.getenv("ORIGINS_ARCHIVED_MODELS")
CATALOG=os.getenv("ORIGINS_ARCHIVED_CATALOG")

class Review(TestCase):
    def test_twelve_distinct_pixel_shapes_and_no_upscale(self):
        self.assertEqual(len(IDENTITIES),12)
        masks=set()
        for k in IDENTITIES:
            a,b=draw(k,16),draw(k,32)
            audit(a);audit(b)
            masks.add(a.getchannel("A").tobytes())
            self.assertNotEqual(a.resize((32,32),Image.Resampling.NEAREST).tobytes(),b.tobytes())
        self.assertEqual(len(masks),12)

    def test_refuse_different_archive(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/"bad.zip";p.write_bytes(b"not the archived model pack")
            with self.assertRaisesRegex(ValueError,"wrong retained"):
                historic(p,p)

    @skipUnless(SOURCE and CATALOG,"uses exact pre-existing archived inputs")
    def test_wrong_catalog_refused_before_export(self):
        with TemporaryDirectory() as folder:
            p=Path(folder);bad=p/"cat.json";bad.write_text("{}")
            with self.assertRaisesRegex(ValueError,"wrong retained legacy catalogue"):
                export(Path(SOURCE),bad,p/"out")
            self.assertFalse((p/"out").exists())

    @skipUnless(SOURCE and CATALOG,"uses exact pre-existing archived inputs")
    def test_exact_semantic_routes_and_deterministic_namespace_only_export(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            for output in ("a","b"):export(Path(SOURCE),Path(CATALOG),p/output)
            name="ORIGINS-Archived-Cave-Ice-Pool-Drops-Editable.zip"
            self.assertEqual((p/"a"/name).read_bytes(),(p/"b"/name).read_bytes())
            with ZipFile(p/"a"/name) as z:
                self.assertTrue(all(n.startswith((f"assets/{NS}/","editable/")) or n=="Identity.json" for n in z.namelist()))
                rows=json.loads(z.read("Identity.json"))
                with ZipFile(SOURCE) as originals:
                    for row in rows["items"].values():
                        self.assertEqual(sha256(originals.read(row["prior_texture"])).hexdigest(), row["prior_png_sha256"])
                self.assertFalse(rows["mounted"])
                for key,row in rows["items"].items():
                    self.assertEqual((row["cmd"],row["carrier"],row["prior_texture"]),
                      (430000+int(key),"echo_shard",f"assets/origins_rpg/textures/item/sprite/{key}.png"))
