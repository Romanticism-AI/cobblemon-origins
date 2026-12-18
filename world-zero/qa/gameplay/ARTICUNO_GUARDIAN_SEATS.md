# Articuno proposed Guardian seats · OFF

This additive evidence does not edit canonical starter placement contracts,
terrain, dungeon mechanics, data packs or default roles. No Minecraft server
or Cobblemon was launched for this work. No proposed species was approved,
selected by a live player, spawned, defeated, or recorded. No egg, loot or
faction policy is enabled.

| Dungeon | Guardian feet proposal | Observation | Detached proposed payout surface | Prior independent return |
|---|---|---|---|---|
| Whiteout Roost, L10 | West Crown Perch, -611/162/-2253 | -606/162/-2256 | Loot -599/162/-2249; egg -596/162/-2253 | 178 dry edges from observation via roofed south/lee spur to old return join |
| Iceglass Relay, L6 | North High Relay, -1437/125/-1874 | -1431/125/-1874 | Loot -1424/125/-1873; no egg | 86 dry edges from observation via cyan east return to the old return bank |

Both candidates are off the original campaign lines; a flat 3×3 support
envelope and three air blocks above each tile sit away from the observer
and never intersect either preserved route. At player-eye height each
observer has a clear ray into the reserved body location. No telegraph
visual or combat is authored. Ordinary routes still function in the offline
graph with the primary entrance excluded and the proposed body volume
reserved. The earlier known chamber routes are reused, but approach
connectors to these new off-route seats, blocked-primary retreat under
actual combat, and animated hitboxes remain to be tested in a native game.

Use `articuno_guardian_seats.py ROOM EXACT_ARCHIVE EXACT_ROOM_PROOF NEW_RECEIPT`
with exact stage-20 865e for Whiteout or exact reviewed triple b6f6a17 for
Iceglass. It decodes relevant canonical Anvil, verifies all 18 pack pins,
records untouched level metadata and relevant region pins, and produces
deterministic reviewed-hash evidence. Use `--verify` to independently
regenerate and verify an existing receipt. `--verify --snapshot FILE` also
rejects any disagreement in a **supplied** already-loaded local read-only
snapshot; exact schema is `room,tier,blocks,occupiedEntities`, where each
row in blocks is `[x,y,z,qualified block id]`. A snapshot is not trusted
authentication or native play evidence. A future live caller must return
unknown for unloaded blocks or missing occupancy and must count actual
entity-box intersections across the full 3×3×3 swept reservation, not just
entity centers. The local check never force-loads the lengthy signed trail.
Nothing in this checker activates a battle, creates or labels an entity,
issues admission, reports a victory, or arms another system.
