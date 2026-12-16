# Stillwing Sanctuary · Articuno's first district

**Scope:** one hand-shaped sanctuary district and its walks, at 320 × 256 blocks. This is not the Articuno realm size and is not an MMO alpha. No geometry, waypoints, viewer, or progression from Quebrada Ciega or the discarded map is used. Articuno can have its own built home; Zapdos and Moltres remain planned.

## Terrain and traversal

A glacial cirque presses on the northern ridge, and its ice tongue drains down the eastern trough into a continuously descending channel. A rock prow on the lee side supports the sanctuary and separates two travel directions; snow/ice follow elevation and exposure, and the authored tree clumps occupy the low leeward bench. The west path approaches in bends up stone risers, not a geometric plaza. The south path has a daylight opening, then a stepped descent with a short lookout branch and a visible onward pass. Shelterwood Pass is the end of this district, not a portal to an existing dungeon or another kingdom.

The player spawns **inside** Stillwing Sanctuary on dry support Y111, feet **X158 Y112 Z116**, yaw **−108°** and pitch **−10°** toward the blue ice screen; the first camera ray reaches glass or ice rather than a pier. The south exit remains a separate departure cue. West entrance: **143/112/113**. South entrance: **159/112/130**. Player eyes are at foot Y + 1.62, not support Y + 1.62. The three services come only from the architecture contract, project-design scope in English: **Hearth & Bell**, **Keeper's Store**, **Trail Desk**. No harvesting, loot, or enemy spawns in sanctuary. The northern approach and first vista are physical geometry, not markers placed to suggest paths.

## Build and check

```sh
cd world-zero/articuno
python3 test_stillwing_terrain.py
STILLWING_ARCHITECTURE=../sanctuary_art.py python3 test_stillwing_terrain.py
python3 stillwing_terrain.py --architecture ../sanctuary_art.py --output /tmp/Stillwing-Sanctuary.json
python3 render_stillwing.py /tmp/Stillwing-Sanctuary.json --out /tmp/stillwing-review
```

The architecture argument is explicit. Running without it exports only terrain with `realms.articuno.status=terrain_only`; no geometry-proof flag falsely becomes built. With compatible art, the module reports even anchor changes as errors. Rendering needs NumPy and Pillow; geometry and tests need the standard library. The review shows height-based color and first solid voxel per camera ray, not shader lighting or a real client screenshot. Cardinal traversal requires real support, body/head clearance and at most one voxel step. It does not certify client lighting, swimming, real stair physics, multiplayer spawn crowding, or player wayfinding without markers. Those remain acceptance gates on a dedicated server. The Java side must handle 20 × 16 chunks without relying on a single oversized forced-load rectangle.
