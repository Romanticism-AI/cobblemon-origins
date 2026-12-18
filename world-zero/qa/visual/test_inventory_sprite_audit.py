from io import BytesIO
import json
from unittest import TestCase
from PIL import Image
from audit_inventory_sprites import examine, stable, semantic

LEGACY={"items":{"11":{"name":"Basalt Knuckle","kind":"drop","shape":"ore","species":"Geodude"}},
        "gear":{"421807":{"id":"loom","name":"Arco de urdimbre","base":"bow","kind":"bow",
                          "species":"Galvantula","profession":"Carpentry"}}}
SCOPE={"scope":"archived","id":"test"}

def png():
    im=Image.new("RGBA",(32,32))
    im.putpixel((1,1),(80,12,45,255))
    p=BytesIO()
    im.save(p,format="PNG")
    return p.getvalue()

def raw(**values):return json.dumps(values).encode()

class SpriteAuditTest(TestCase):
    def test_off_pack_atlas_is_not_a_sprite(self):
        data={"assets/origins_guards/models/item/guard.json": raw(elements=[{}],textures={"0":"origins_guards:item/guard"}),
              "assets/origins_guards/textures/item/guard.png":png()}
        rows, skip=examine(data,SCOPE,LEGACY)
        self.assertEqual(rows,[])
        self.assertEqual({v["role"] for v in skip},{"3d_model","surface_used_by_model"})

    def test_generated_icon_needs_carrier_override(self):
        data={"assets/origins_geodude/models/item/pebble_guard_icon.json":
                  raw(parent="minecraft:item/generated",textures={"layer0":"origins_geodude:item/pebble_guard_icon"}),
              "assets/origins_geodude/textures/item/pebble_guard_icon.png":png()}
        rows,_=examine(data,SCOPE,LEGACY)
        self.assertEqual(rows[0][-1]["role"],"flat_unbound_model")
        data["assets/minecraft/models/item/shield.json"]=raw(overrides=[
            {"model":"origins_geodude:item/pebble_guard_icon","predicate":{"custom_model_data":99}}])
        rows,_=examine(data,SCOPE,LEGACY)
        self.assertEqual((rows[0][-1]["role"],rows[0][-1]["binding"]["cmd"]),("flat_bound",99))

    def test_same_semantic_legacy_slot_across_held_and_flat(self):
        self.assertEqual(semantic("origins_rpg:item/loom_pull1","",{"cmd":421807,"carrier":"bow"},LEGACY)[:2],
                         ("legacy/equipment/loom","pull1"))
        self.assertEqual(semantic("origins_rpg:item/sprite/11","",None,LEGACY)[2]["name"],"Basalt Knuckle")

    def test_world_trim_skin_excluded(self):
        rows,skip=examine({"assets/origins_rpg/textures/trims/models/armor/float.png":png()},SCOPE,LEGACY)
        self.assertEqual(rows,[])
        self.assertEqual(skip[0]["role"],"non_inventory_surface")

    def test_pixel_digest_independent_of_container_compression(self):
        image=Image.open(BytesIO(png())).convert("RGBA")
        out=BytesIO();image.save(out,format="PNG",compress_level=0)
        self.assertEqual(stable(image),stable(Image.open(BytesIO(out.getvalue())).convert("RGBA")))
