# Stormlee Sanctuary | Zapdos terrain sandbox

This is a 320 × 248 **isolated terrain and arrival prototype**, not playable Zapdos, its final size, or a coordinate reservation in the main realm. It does not use the Articuno or Quebrada Ciega terrain, buildings, or site geometry. The render shares only the generic voxel/ray primitives used to review other maps.

## Regional section

A stepped basalt fault shelters the first refuge from the exposed activity ridge to its west. Lower ground opens to the east, where two channels and flood benches share the same downhill drainage. Reeds, willows, mud and the way toward a work shelf reflect an exchange landscape, not a high glacial valley recolored in green. A dry shelf allows **Reedlock Causeway** to bridge the two **wet** threads, without a broad fake platform across the dry island between. The main trade road then rises gradually to the awning of **Tollreed Exchange**. The alternative is an exploratory branch along the west wet-meadow verge, not another entrance to the same puzzle.

**Stormlee Sanctuary** uses dry floor Y87 with local candidate spawn **X132 Y88 Z113**, yaw −79°, pitch −3°. The southeast departure opens at **145/88/121**. Arrival services, only if the independently authored shelter is mounted, remain **Rain Gauge**, **Stormkeeper’s Bench**, and **Levee Desk**. The main dry tread avoids the lateral architecture. No teleport, hostile spawns, sell/shop systems or ritual shortcut live here. The candidate spawn is mock-world geometry only; all three realm registry entries remain `planned`, and the central pack is unchanged. Mortar, flora, cloud cover and sight/readability under actual Minecraft lighting remain unfinished.

## Assemble proof

```sh
cd world-zero
python3 zapdos/test_stormlee_terrain.py
STORMLEE_ARCHITECTURE=zapdos/stormlee_art.py python3 zapdos/test_stormlee_terrain.py
python3 zapdos/stormlee_terrain.py --architecture zapdos/stormlee_art.py --output /tmp/Stormlee-Sanctuary.json
python3 zapdos/render_stormlee.py /tmp/Stormlee-Sanctuary.json --out /tmp/stormlee
```

Without the independent Art source, the generator reports `terrain_only`. NumPy/Pillow are needed for the optional eye-height render, not for geometry. Four tests cover dry arrival, paths toward the causeway and exchange, two hydrologic threads, and a **geometry-only, disposable** exporter compile (removes the dormant realm payload in a copy; no realm runtime is booted). The richer shelter case passes the same tests against its local art source. The causeway and approach both exist in the voxel model; no Cobblemon or multiplayer launch was run. Approximate hand-rendered graphics are proof of layout, not final texture/lighting or character identity sign-off.
