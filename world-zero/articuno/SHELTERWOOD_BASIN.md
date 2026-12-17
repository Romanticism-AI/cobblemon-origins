# Shelterwood Basin | Articuno levels 1–3

This module extends the **published Stillwing Sanctuary** directly, while preserving every original column, sanctuary overlay and respawn coordinate. It does not read discarded map, settle a future realm boundary, or add an independent click-through preview.

## Walk from the sanctuary

Begin inside **Stillwing Sanctuary**. The south departure leads down **Shelterwood Pass** and crosses the physical world seam at X93 Z256. **Frostpine Trail** follows the sheltered side of the moraine. It divides into the dry **Frostpine Hollow** loop and an optional detour to the wetter **Meltwater Bank**: a channel that descends from Y66 to Y59, wet sediments and ground vegetation on the floor, conifers apart from the wettest ground. There is no requirement to collect or enter a hunt to reach **Moraine Intake**.

At the moraine the route bends into one working brace at a seam in the stone, not a copied monumental gate. Approach **Moraine Intake** at X145 Y73 Z385, from the north. The opening is visible from three bends at eye height; the lower tunnel continues through X145 Y73 Z386 if the dungeon source is provided. Ice and rock cap the new entrance without obstructing the assigned underground overlay.

The geometry manifest includes mapped, dry and **reachable** spots: 46 candidate hunt cells in **Frostpine Hollow** (the 11 previously reviewed positions remain intact), 28 in **Meltwater Bank**, and three **Frostpine Timber** physical spruce targets outside the trail with adjacent usable positions. These are destinations, not an assertion of mobs/rewards or combat implementation. Keeper’s Store remains the original endpoint. Blueprint seam 320 × 432 (138,240 columns, 540 chunks) is not the extent of the full Articuno realm.

## Build from the published package

```sh
# Use the geometry source rebuilt from the published sanctuary's Articuno files,
# and the existing checked-in Minecraft 1.21.1 ZIP.
export STILLWING_GEOMETRY=world-zero/build/Stillwing-Sanctuary.json
export STILLWING_PUBLISHED_ZIP=world-zero/preview/ORIGINS-Stillwing-Sanctuary-Minecraft-1.21.1.zip
export MORAINE_DUNGEON=world-zero/articuno/moraine_dungeon.py
python3 world-zero/articuno/shelterwood_sector.py \
  --stillwing "$STILLWING_GEOMETRY" --published-zip "$STILLWING_PUBLISHED_ZIP" \
  --dungeon "$MORAINE_DUNGEON" --output world-zero/build/Shelterwood-Basin.json \
  --manifest world-zero/build/Shelterwood-Content.json
python3 world-zero/articuno/test_shelterwood_sector.py
python3 world-zero/articuno/render_shelterwood.py world-zero/build/Shelterwood-Basin.json \
  --out world-zero/build/Shelterwood-Basin-Route-Review.jpg
```

The default checks source SHA-256, ZIP Git blob against public commit `0dce4881c65bf26884d81453fa44c2cade646e8f`, outer report and nested archive CRC. Use `--allow-revised-stillwing` only if producing geometry and ZIP from a deliberately updated sanctuary snapshot. The render needs NumPy and Pillow; geometry and tests use the standard library. In a standalone build without Canon's source, omit the dungeon argument and expect `entrance_geometry_only`, never a claimed dungeon playthrough.

## Verification and current limits

The exact combined published-base fixture reached **135,092** physical foot positions, all authored new lane centerlines, the two hunt areas, all three resource use positions, and the entrance plus the first interior step. Four tests cover the original package and unchanged base, physical seam, route and aperture, river grade, and the off-trail content points. The evidence panel uses the generated blocks, not concept art or Minecraft screenshots. The near approach and dry hollow have softened shoulders; later cut walls still need a visual pass and the exterior is not signed off artistically. Live Java multiplayer, encounter/harvest dispatch and human wayfinding are different tests and not certified by this module.
