# Frostpine Field Set · Articuno

Three distinct Minecraft RPG props tied to existing item identities. This pack
does not add an item source, change combat, unlock Wind Barrage, or implement a
profession. Moraine Pick remains the current Tier II access tool; Frostiron Ore
is the Miner sample. Frostiron Ingot keeps its separately reserved 423214 ID.

| Item | Exact item identity | 1.21.1 vanilla base | CustomModelData |
| --- | --- | --- | ---: |
| Frostiron Ore | frostiron_ore | raw_iron | 423213 |
| Moraine Pick | moraine_pick | stone_pickaxe | 423215 |
| Windfeather Bow | windfeather_bow | bow | 423202 |

The ore has pale iron-rich fractured faces against glacial shale. The Moraine
Pick's asymmetric icy fork and dark leather haft identify the profession tool
without looking like a recolored axe. The Windfeather Bow's curved laminated
outline, pale featherlike tips, and dark green bow limbs separate the bow
visually from both. The refreshed bow is the same gameplay item and exports
four draw states, including idle. This pack does not add new combat actions.

## Build and choose a pack

Pillow is required. From the repository root:

    python3 world-zero/articuno/build_starter_art.py --output build/stillwing-starter-art
    python3 world-zero/articuno/build_frostpine_art.py --output build/frostpine-field-art \
      --underlay build/stillwing-starter-art/ORIGINS-Stillwing-Starter-Pack.zip --combined

**ORIGINS-Frostpine-Field-Combined.zip** is one pack containing both the original
Stillwing Starter art and this set, preserving the original pack metadata. Do
not enable that combined ZIP alongside the two fragments. The uncombined
**ORIGINS-Frostpine-Field-Art.zip** requires stacking above the same packs entered
via --underlay. If using an older ORIGINS Models or Signature pack, supply it
before the Starter underlay, in lowest-to-highest client priority order. The
compiler retains exact legacy draw predicates and all unrelated model IDs. It
only replaces an existing 423202 when its models are already named Windfeather
Bow, and refuses a colliding identity. It does not replace pack paths outside
the specified art model set.

**ORIGINS-Frostpine-Field-Blockbench.zip** contains six .bbmodel files with
embedded atlas, named elements and outliner groups: ore, pick, and four draw
states. All matching 32px transparent PNGs are separate. In Blockbench extract
the ZIP and use File → Open Model. Minecraft's 1.21.1 solid variant uses the
exported model as its inventory representation; the standalone icon sprites are
available for handouts, atlas or a later alternate 2D pack.

## Verified and still needed

- Standalone field pack, standalone Starter underlay + combined pack, legacy
  Models pack and older Signature pack with the Starter underlay were built
  and verified. Existing IDs 423210–423212 and original item assets stay
  intact; unrelated predicates including the vanilla bow draw remain correct
  under the exact supplied layer order.
- All six model geometry/source pairs and PNGs validated, with aligned UVs,
  rotations, embedded atlas and real alpha. The left/right view estimates and
  16px shrink proof were rendered offline from the exact source, not client
  screenshots. The bow remains intentionally slim while held; confirm string
  readability and hand alignment against the crosshair in a real client.
- Actual Minecraft/Blockbench client verification still needs inventory,
  ground, first/third person both hands and full draw. No new EULA accepted.
