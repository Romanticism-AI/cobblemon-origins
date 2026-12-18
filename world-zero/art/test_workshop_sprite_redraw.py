import json,os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from zipfile import ZipFile
from PIL import Image
from workshop_sprite_redraw import ITEMS,NS,draw,export,ROUTES
from issued_material_sprite_batch import audit,ingot_16,wrap_16

ROOT=Path(__file__).resolve().parents[1]
PRIOR=os.getenv("ORIGINS_WORKSHOP_BEFORE")
class WorkshopPixels(TestCase):
    def test_exact_identity_table(self):
        items=json.loads((ROOT/"profession_chains.json").read_bytes())["items"]
        for key in ("frostiron_brace","cistern_fitting","meltwater_cake"):
            self.assertEqual((ITEMS[key].name,ITEMS[key].carrier,ITEMS[key].cmd),
                             tuple(items[key][k] for k in ("name","base","cmd")))
        self.assertIn("('Frostiron Ore','raw_iron',423213)",(ROOT/"articuno/build_frostpine_art.py").read_text())
        self.assertEqual((ITEMS["frostiron_ore"].carrier,ITEMS["frostiron_ore"].cmd),("raw_iron",423213))

    def test_native_alpha_and_independent_editable_geometry(self):
        for key in ITEMS:
            a,b=draw(key,16),draw(key,32)
            audit(a);audit(b)
            self.assertNotEqual(a.resize((32,32),Image.Resampling.NEAREST).tobytes(),b.tobytes())

    def test_ore_and_brace_read_separately_from_previous_batch(self):
        self.assertNotEqual(draw("frostiron_ore",16).getchannel("A").tobytes(),ingot_16().getchannel("A").tobytes())
        self.assertNotEqual(draw("frostiron_brace",16).getchannel("A").tobytes(),wrap_16().getchannel("A").tobytes())
        self.assertEqual(len({draw(k,16).getchannel("A").tobytes() for k in ITEMS}),4)

    def test_wrong_prior_refused_before_output(self):
        with TemporaryDirectory() as temp:
            p=Path(temp); (p/"frostiron_ore.png").write_bytes(b"not the original")
            with self.assertRaisesRegex(ValueError,"wrong historical"):
                export(p/"out",p)
            self.assertFalse((p/"out").exists())

    @skipUnless(PRIOR,"requires external hash-pinned original art")
    def test_exact_comparison_optional_namespace_and_repeat(self):
        with TemporaryDirectory() as temp:
            p=Path(temp)
            export(p/"a",Path(PRIOR));export(p/"b",Path(PRIOR))
            name="ORIGINS-Workshop-Batch-Two-Editable.zip"
            data=(p/"a"/name).read_bytes()
            self.assertEqual(data,(p/"b"/name).read_bytes())
            with ZipFile(p/"a"/name) as z:
                self.assertTrue(all(x.startswith((f"assets/{NS}/","editable/")) or x=="Identity.json" for x in z.namelist()))
                self.assertNotIn("pack.mcmeta",z.namelist())
                ids=json.loads(z.read("Identity.json"))
                self.assertFalse(ids["pack_mount"])
                for k,row in ids["items"].items():
                    self.assertEqual(row["existing_routes_untouched"],ROUTES[k])
