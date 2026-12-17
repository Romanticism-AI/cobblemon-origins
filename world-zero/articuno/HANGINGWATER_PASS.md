# Hangingwater Pass | Articuno levels 4–6

A physically connected terrace above the original Shelterwood Basin. This extension preserves all columns and sparse block edits for z=0…431, all old arrival/respawn coordinates, original Moraine Intake passage, and original quest/realm metadata. It does not claim entire Articuno completion.

The path runs from the outdoor eastern bypass across the seam at X174 Y85 Z432, rounds Frostiron Cut, passes the Hangingwater Forge and former water-control works, and reaches the north-facing **Iceglass Relay** (X214 Y79 Z553). The new quarry uses iron-bearing stone rather than display nodes, and the Forge stands beside an elevated tributary down to a lower valley, on a dry freight shelf. Level 3 and Level 6 do not share an entrance, lock or geometric room: the relay can host the separate authored indoor section, and the new terrain does not change the earlier dungeon or require an invented exit.

### Exact authored anchors (X/Y/Z)

| Site | Block | Standing / entrance |
|---|---|---|
| Frostiron Cut 1 | 152/80/475 | 152/81/476 |
| Frostiron Cut 2 | 150/80/480 | 151/80/480 |
| Frostiron Cut 3 | 147/79/486 | 148/80/486 |
| Hangingwater Forge | Blast Furnace 190/76/492 | 188/76/490 |
| Iceglass Relay | Exterior center at X214 Z553 | 214/79/553; enters 214/79/554 |

### Build from the integrated source

```sh
python3 world-zero/articuno/hangingwater_pass.py \
  --shelterwood /tmp/3478de3/Shelterwood-Basin.json \
  --dungeon world-zero/articuno/iceglass_dungeon.py \
  --output /tmp/3478de3/Articuno-Hangingwater-Pass.json \
  --manifest /tmp/3478de3/Hangingwater-Content.json
HANGINGWATER_SOURCE=/tmp/3478de3/Shelterwood-Basin.json \
ICEGLASS_DUNGEON=world-zero/articuno/iceglass_dungeon.py \
python3 world-zero/articuno/test_hangingwater_pass.py
python3 world-zero/articuno/render_hangingwater.py \
  /tmp/3478de3/Articuno-Hangingwater-Pass.json --out /tmp/3478de3/Hangingwater-Pass-Route-Review.jpg
```

Use the actual integrated (320 × 432) Shelterwood geometry from commit `3478de35d2c00f3345d7a9cd52b61ab3f67d7228` or an explicitly rebased descendant, never the earlier Quebrada prototype or a flat substitute. The 4–6 output extends to **320 × 608 / 194,560 columns**. This is a district envelope and production compositor will need a deliberate load-window budget. The CLI attaches a hash of the actual input; without the separate Iceglass source it reports only `entrance_geometry_only`. Production resource/forge and dungeon runtime may consume the manifest, but they are not created by this terrain module. Terrain, reachability and geometry optics can be verified separately from active Minecraft/Fabric multiplayer.

The source fixture here reached 189,826 foot positions; original Moraine entry at 300 and new Relay entry at 495 cardinal moves from Stillwing, with the threshold beyond the door at 496. Tests also measure direct level 3 to level 6 separation, safe stands, water grade and three real eye rays. The review JPEG is actual block rendering at eye height, not a screenshot from Minecraft or art approval.
