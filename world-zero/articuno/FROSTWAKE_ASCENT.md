# Frostwake Ascent | Articuno levels 7–10

**Continues the actual Articuno map.** Stormlee, Emberwell and prior rejected worlds are not inputs. This module does not replace the 0–607 rows/blocks, Stillwing respawn, the Frostiron loop, or either earlier dungeon. It appends z=608–799 to the 320-wide region; the resulting **320 × 800 / 256,000 columns** is a proven regional prototype, not an entire MMO continent or a production realm server.

From **Hangingwater Pass**, the outdoor trail crosses the southern seam at X180 Y106 Z608. **Frostwake Ascent** follows the directional ridgeline into snow. The short **Northwind Traverse** keeps near the exposed high edge; the longer **Leeward Switchback** uses lower rock cover. Both reach the west-facing entry at **X95 Y122 Z744**, then open into **Whiteout Roost** at X94 Y122 Z744. High approach and sheltered alternate are both physically walkable; the geometry module does not simulate wind or activate combat. A rocky lip hides the door before the last bend; the actual door is visible from the two later player-eye checkpoints. The boss platform itself is an open-air saddle, not another corridor under an artificial terrain roof. Encounter actors and shelters are reported as geometry targets, not spawns or rewards.

## Rebuild and review

```sh
python3 world-zero/articuno/frostwake_ascent.py \
  --hangingwater /tmp/Articuno-Hangingwater-Pass.json \
  --dungeon world-zero/articuno/whiteout_roost.py \
  --output /tmp/Articuno-Stillwing-to-Whiteout-Roost.json \
  --manifest /tmp/Whiteout-Roost-Content.json
HANGINGWATER_GEOMETRY=/tmp/Articuno-Hangingwater-Pass.json \
WHITEOUT_DUNGEON=world-zero/articuno/whiteout_roost.py \
python3 world-zero/articuno/test_frostwake_ascent.py
python3 world-zero/articuno/render_frostwake.py \
  /tmp/Articuno-Stillwing-to-Whiteout-Roost.json --out /tmp/Frostwake-Ascent-Route-Review.jpg
```

The render is inspection of generated voxel shapes at human eye height, not a Minecraft screenshot or art acceptance. Tests prove 249,580 reachable foot positions on the exact integrated input, all 383 route-center points, both arrival/door states, both swept terrain and dry seats, four chamber targets and three pockets, unobstructed air above the active arena and rivers flowing downhill. Shortest distance from Stillwing is 495 physical cardinal moves to Iceglass and 691 to Whiteout; their true separation is at least the difference. Production packaging needs the intentional 1,000 chunk envelope and real Minecraft/Fabric preflight; party encounter runtime and user-facing readability remain separate acceptance gates.
