from hashlib import sha256
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json
from PIL import Image
from issued_material_sprite_batch import DRAW, ITEMS, NS, audit, export

ROOT=Path(__file__).resolve().parents[1]


class NativePixels(TestCase):
    def test_existing_ids_and_carriers_are_exact(self):
        table=json.loads((ROOT/"profession_chains.json").read_bytes())["items"]
        for key in ("stormfern_wrap","reedlock_poultice","blackglass_rivet"):
            i=ITEMS[key]
            self.assertEqual((i.name,i.carrier,i.cmd),tuple(table[key][k] for k in ("name","base","cmd")))
        self.assertIn("('frostiron_ingot',130,423214,'Frostiron Ingot Q1'",(ROOT/"profession_chains.py").read_text())
        self.assertEqual((ITEMS["frostiron_ingot"].carrier,ITEMS["frostiron_ingot"].cmd),("iron_ingot",423214))

    def test_actual_16_and_redrawn_32_have_alpha_margins(self):
        for lo,hi in DRAW.values():
            a,b=lo(),hi()
            self.assertEqual((a.size,b.size),((16,16),(32,32)))
            audit(a);audit(b)
            self.assertNotEqual(a.resize((32,32),Image.Resampling.NEAREST).tobytes(),b.tobytes())

    def test_material_silhouettes_distinct_and_single_piece(self):
        silhouettes={}
        for key,(lo,_) in DRAW.items():
            mask=lo().getchannel("A")
            filled={(x,y) for x in range(16) for y in range(16) if mask.getpixel((x,y))}
            silhouettes[key]=filled
            reached={next(iter(filled))}
            while True:
                prior=len(reached)
                reached|={(x+i,y+j) for x,y in reached for i in (-1,0,1) for j in (-1,0,1)
                           if (x+i,y+j) in filled}
                if prior==len(reached):break
            self.assertEqual(reached,filled,key)
        for (_,a),(_,b) in combinations(silhouettes.items(),2):
            self.assertLess(len(a&b)/len(a|b),.68)

    def test_export_is_repeatable_and_only_namespace_assets(self):
        with TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"a",Path(tmp)/"b"
            da=export(a);db=export(b)
            self.assertEqual(da,db)
            archive="ORIGINS-Issued-Workshop-Materials-Visual-Candidate.zip"
            self.assertEqual((a/archive).read_bytes(),(b/archive).read_bytes())
            with ZipFile(a/archive) as z:
                self.assertTrue(all(n.startswith((f"assets/{NS}/","editable/")) or n=="Identity.json" for n in z.namelist()))
                self.assertNotIn("pack.mcmeta",z.namelist())
                for identity in da["items"].values():
                    self.assertEqual(sha256(z.read(identity["native16"])).hexdigest(),identity["native16_sha256"])
                    model=json.loads(z.read(identity["model"]))
                    self.assertNotIn("overrides",model)
                    self.assertEqual(model["parent"],"minecraft:item/generated")
