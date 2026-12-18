# Four workshop material sprites (namespace-only)

The canonical prior item identities are unchanged:

| Item | Vanilla carrier / CMD | Pixel silhouette |
|---|---|---|
| Frostiron Ingot | iron_ingot / 423214 | Wide cast bar, beveled cold metal |
| Stormfern Wrap | paper / 423241 | Open gauze roll, diagonal fern wrap and cloth tail |
| Reedlock Poultice | paper / 423242 | Round sealed compress, pinched top and tied seam |
| Blackglass Rivet | copper_ingot / 423243 | Thin copper shaft and distinct broad hammered head |

Each has a separately hand-pixeled native 16×16 icon and editable 32×32
detail variant. Neither drawing is a resized version of the other.
Transparent borders and binary alpha are checked against both light and
dark backgrounds. The true-size sheet places the original images at 1×.
The ZIP contains standalone namespaced generated-model candidates and
source PNGs. It has no minecraft namespace aliases, global overrides,
pack metadata, new item identity, recipe, or server configuration.
Installing a consumer binding is a separate decision; the PNG and model
existence alone does not change in-game rendering or the material rules.

To export: python3 world-zero/art/issued_material_sprite_batch.py NEW_OUTPUT.
Tests: Python unittest test_issued_material_sprite_batch from world-zero/art.
This is flat icon evidence, not an actual Minecraft screenshot or binding.
