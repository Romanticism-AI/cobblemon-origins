# Minecraft RPG inventory benchmark: measure the assets, not screenshots

These are measurements of exact publisher releases and an art direction for
ORIGINS. No third-party art is installed, re-exported or copied into our art.

| Artifact and namespace | PNG files | Exactly 16×16 | Exactly 32×32 | Confirmed tall animation sheets* |
| --- | ---: | ---: | ---: | ---: |
| [Hypixel official SkyBlock pack][hypixel-api], format 88, `assets/hypixel_skyblock/textures/item/` | 1,808 | 1,714 | 41 | 37 |
| [FurfSky Reborn 1.9.2 FULL for 1.21][furfsky], `assets/cittofirmgenerated/textures/item/` | 3,104 | 2,545 | 271 | 225 |

* Height greater than width plus a neighboring `.png.mcmeta` declaring
animation. Counts describe PNGs, not registered items or frames. They exclude
GUI layouts, mobs, skins, and atlas textures outside the named folder. The
remaining sizes are not necessarily alternate hand-drawn inventory icons.

- Hypixel's Great Spook Staff routes the GUI, ground and fixed display to a
  16×16 PNG and hands to a separate 32×32 PNG. The staff's item JSON explicitly
  selects the display context. Hyperion and Aspect of the End in this official
  pack are 16×16. The [official launch][hypixel-post] distinguishes this pack
  from community work. FurfSky's releases can change the mix; compare the
  same version, not the dimensions of an enlarged sheet.
- [Wynncraft's artist job brief][wynn-brief] lists item sprites as a separate
  asset category; [WynnPack artist zeldahuman][wynn-artist] describes using
  Blockbench plus painted maps for 3D skins. The [official item API][wynn-api]
  exposes model references, not the PNG dimensions. We did not establish a
  representative current native pack sample, so we cannot claim Wynncraft
  standardizes on either 16×16 or 32×32. The fan-made [32x-WynnPack][wynn-fan]
  is an upscaled alternative, not evidence of current official dimensions.

## Decision for ORIGINS, not a change to distributed assets

- Flat inventory items start on a native **16×16** grid. A simple silhouette,
  clearly differentiated material masses and uninterrupted functional parts
  matter more than the number of pixels. Use one focal highlight cluster;
  don't turn outlines into a chain of unrelated specks. A blade tip and handle
  cap should read as intact and intentional, not end in an unexplained line.
- Compare at the **same on-screen slot size** in inventory and hotbar. A
  32×32 file shown 1:1 alongside a smaller sprite is not a fair in-game
  comparison. Inspect on light and dark slots in color and as silhouettes.
  Actual client cropping and model transforms must be measured in the client,
  not inferred from the PNG having a transparent border.
- Reserve **32×32** for a justified design that reads better at equal visual
  size, or as an intentionally different held model texture. Keep existing
  model bindings intact. The modern selector is documented starting in
  [Java 1.21.4][mojang]; there is no assumption that it will work on the
  pinned ORIGINS Java 1.21.1 stack. No version upgrade is made by this audit.
- Eight previous 32×32 studies remain out of the active pack; a successful
  byte export is not a visual approval. In particular the Repair Kit
  silhouette should be identifiable without guessing its contents, and
  Thermal Mantle needs an unmistakable sleeveless drape before any binding.

## Reproduce from publisher downloads

```sh
python world-zero/art/benchmarks/measure_item_pngs.py /local/hypixel-88.zip \
  assets/hypixel_skyblock/textures/item c36ec7a1d7554216757ce24ffb7d7f10c3959e62
python world-zero/art/benchmarks/measure_item_pngs.py /local/furfsky-full.zip \
  assets/cittofirmgenerated/textures/item 5b0b6f7e60bce9f966acfbdc47c3c1d7759f632d
```

The script reads publisher-pinned ZIP bytes and the PNG IHDR headers; it does
not simulate a client renderer. Exact Hypixel snapshot URL is
[pack format 88][hypixel-zip].

[hypixel-api]: https://api.hypixel.net/v2/resources/packs
[hypixel-post]: https://hypixel.net/threads/hypixel-skyblock-0-26-skyblock-resource-pack-loadouts-security-quest-and-more.6117801/
[hypixel-zip]: https://resourcepacks.hypixel.net/SkyBlock/aab88e79-2cb6-4636-951e-57962f18f90f/88.zip
[furfsky]: https://modrinth.com/resourcepack/furfsky-reborn/version/8DzcDe5O
[wynn-brief]: https://ct.wynncraft.com/apply/mod
[wynn-artist]: https://forums.wynncraft.com/threads/3d-models-confusion.274597/
[wynn-api]: https://docs.wynncraft.com/modules/item-recipe/quick-search-items
[wynn-fan]: https://github.com/aws404/32x-WynnPack
[mojang]: https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-4
