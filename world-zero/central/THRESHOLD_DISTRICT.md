# Threshold Archive: neutral terrain district

The local area spans 192×176 columns (x −96…95, z −83…92), without a kingdom, realm binding, spawn or teleport. The Sage occupies a repaired hall at the head of a low, broken alluvial fan. The western aqueduct climbs into a rock shelf, the eastern freight road widens where carts would stage, and the southern trail passes through old silt controls. A secondary shoulder brings the inspection cistern into view without forcing players through water. No NPC or progression is activated.

For composition, instantiate `District`; `get(x,y,z)` samples the exact local block, including the lake and transparent inspection bed. `export(put, origin)` reserves the translated bounds; `origin=(world_x, world_support_y, world_z)` maps local (0,80,0), not player feet. Supply an empty site volume above that export cap, and match the grades/three-block clearance before activating the outer sockets. Their local feet positions and outward normals are:

- West: (−96,74,−35), ← x, High Aqueduct.
- East: (95,77,−18), → x, Freight Shelf.
- South: (17,73,92), → z, Silt Stair.
- Sage: (−2,81,−11), inland. Not a spawn.

Do not assign factions from orientational names. The outer sockets are actual last safe feet on the vertical tile seam; no safe traversal outside the known volume is implied. Existing vanilla weather, gravity or crop logic is outside this visual module. If this gets activated, enclose/merge the wet southeast surface into downstream terrain so it has no artificial tile-edge waterfall.

```sh
python3 world-zero/central/threshold_archive.py
python3 world-zero/central/threshold_district.py --report build/threshold-check.json
```

Offline checks validate dry adjacent connected movement, at most one block grade change per route-centerline step, no jumping or movement through water/air support, three-wide outer sockets, unobstructed aimed markers from normal player eye height, and the glass cistern bed visible from the side trail. This is not a Minecraft client test or visual quality acceptance.
