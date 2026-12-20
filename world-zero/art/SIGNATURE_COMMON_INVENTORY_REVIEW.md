# Three common materials and optional six-icon art pack

Original manual 32px variants: Glacial Shard long sharpened pale-blue
facets, Ironstone Chip broad low cut stone with oxidized seam, and Dusk
Soot granular low ash spill with uneven edge rather than a black lump.
Compared exact stock Java 1.21.1 amethyst, raw iron and charcoal at 16/32
on light/dark slots and silhouette. No reference pixels imported.
Exact common archive SHA256
d297ac1cdd3c0ff745839b6b6b5834a10e9cab66f12397f70d1c9112fe467645.

The separate optional 1.21.1 resource pack binds these three common
and three optional rare studies to their actual six canonical registry
model data values, using the unused carrier prismarine crystals. Every
selected threshold is immediately followed by an explicit stock-texture
fallback. Unknown model numbers and every other reserved registry
identity retain the ordinary carrier appearance. Exactly 12 overrides,
8 parsed client model JSONs, no datapack or issuing command. The official
client model parser decoded all eight and the twelve override list
entries; actual in-game rendering still unverified. Review only,
no production approval or mount. Exact pack SHA256
69d07d33103adad0b0518df69df5d11dadf4ff0ffb687a124597a39441754ec1.

```sh
python3 -B world-zero/art/test_signature_common_inventory_review.py
python3 -B world-zero/art/signature_common_inventory_review.py Commons-Review.zip
ORIGINS_DROP_REGISTRY_REPORT=EXACT_REGISTRY_REPORT python3 -B world-zero/art/test_signature_drop_resource_review.py
python3 -B world-zero/art/signature_drop_resource_review.py EXACT_REGISTRY_REPORT Optional-Art.zip
python3 -B world-zero/qa/verify_signature_drop_art.py Optional-Art.zip EXACT_CLIENT.jar EXACT_SERVER.jar
```
