# Historical warm-family inventory redraw (six)

Source-only art for six witnessed echo_shard owners from the pinned Legacy-Catalog and ORIGINS-3D exports. These are the **archived** keys, not active Moltres drops, eligibility, regions, loot rates or aliases. English comparison labels do not rename original records. No legacy files deleted, no pack metadata/generated overrides or models output.

- Sandshrew 430161: a low scalloped scale and a thin layered rim rather than a generic gold nugget.
- Sandslash 430162: a single broad pale talon with a curved taper rather than three bright claws.
- Dugtrio 430272: three separated wiry whiskers from one root; no fleshy mass or trophy.
- Vulpix 430291: warm russet fur curl with true negative space rather than an orange stamped disc.
- Numel 430841: jagged charcoal clinker around one glow seam; angled crest and visible dull exterior keep it a coal ember, not an explosion.
- Camerupt 430842: cooled ash-grey tabular plate with subtle oxide bedding; no orange flames. Low profile intentionally distinct from the adjacent warm crest.

Same-scale boards use exact historical source RGBA and nearest-neighbor 32/16 previews on dark and light backgrounds, with literal 16px insets. No Minecraft view is asserted.

```sh
python world-zero/art/archived_warm_drops.py ORIGINS-3D.zip Legacy-Catalog.json NEW_OUTPUT_DIRECTORY
ORIGINS_OLD_3D=/path/to/ORIGINS-3D.zip ORIGINS_OLD_CATALOG=/path/to/Legacy-Catalog.json \
python -m unittest discover -s world-zero/art -p test_archived_warm_drops.py -v
```
