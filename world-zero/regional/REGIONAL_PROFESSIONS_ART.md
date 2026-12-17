# Regional profession art (optional, dormant)

| Realm | English item name | Vanilla item | Exact CMD |
|---|---|---|---:|
| Zapdos | Stormkeeper Shears | shears | 423230 |
| Zapdos | Stormfern Fiber | string | 423231 |
| Moltres | Ashford Pick | wooden_pickaxe | 423232 |
| Moltres | Blackglass Copper | raw_copper | 423233 |

Source names and IDs match `world-zero/realm_harvest.py`. Only cosmetics: it does not select or enable realms, grant items, change recipes, or touch the live server. The art is original: verdigris opening and brass pivot for the weather tools, hooked reed/fiddlehead for the fiber, broad ashglass and warm collar for the pick, low angular copper seams for the ore. Each item ships a PNG sprite independent from its textured cuboid geometry; the 1.21.1 GUI uses the 3D presentation, not its PNG sprite.

Run with Python and Pillow from repository root:

```sh
python3 world-zero/regional/build_regional_art.py --output build/regional-art
python3 world-zero/regional/build_regional_art.py --output build/regional-upgrade \
    --underlay /path/to/ORIGINS-Frostpine-Field-Combined.zip
```

Use the standalone pack on top of the ORIGINS packs tested here (none of their item model keys are changed by this standalone overlay), or replace the supplied underlay with the separate Combined ZIP. Do not load both outputs at once. If another client pack touches shears, string, wooden pickaxe, or raw copper, prefer Combined with that full combined pack provided as the underlay. Known exact duplicate IDs are refused; the neighbouring numeric model selections are checked offline because Java 1.21.1 CMD conditions compare >=, not equality. Existing files outside the four vanilla model keys are byte-preserved, including pack metadata, legacy items and Frostpine overrides. Blockbench source PNGs and named geometry are in a separate ZIP; File > Open Model, with embedded 64px atlas.

Verified exact model selection, deterministic generation, transparent sprites, model bounds, same display poses and UVs in pack/editor files, and unchanged legacy+Stillwing+Frostpine files. Minecraft/Blockbench client acceptance, hand framing and lighting are not certified.
