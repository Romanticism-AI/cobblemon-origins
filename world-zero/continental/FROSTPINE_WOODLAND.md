# Frostpine Woodland

A 156 × 152-block glacial woodland extension around Frostpine Hollow, not a replacement for it. The west moraine spine, east tree bank and low kettle each have a separate silhouette and elevation. A narrow ice outwash bends beneath the walking loop; stretches of calcite drift, exposed rock and snow pull the eye along the contours. Trees cluster against the terrain's lee sides instead of scattering across the wettest floor. There are seven dry trail segments, connecting to the old road and both shoulders of the existing pocket without drawing a shorter mandatory journey through it.

| Contact | Old feet | First new feet |
|---|---|---|
| Road Shoulder | (−1265,111,−475) | (−1265,111,−474) |
| East Hollow Shelf | (−1269,103,−450) | (−1268,103,−450) |
| West Hollow Shelf | (−1301,103,−448) | (−1302,103,−448) |

Full-block foot and headroom validation covers every authored route sample, three dry contacts, and the reversed ridge route. Three exact player-eye views reach distinct authored features over 76.7, 30.2 and 67.5 blocks; these are ray checks, not artistic closure or live-camera approval. This work does not place mobs, enroll gathering nodes, change any ore, alter the previous pocket, or activate a realm.

## Offline geometry

    python3 world-zero/continental/frostpine_woodland.py       --mask /path/to/continent/Continental-Masks.json.gz       --artifacts /path/to/canonical-build --out build/frostpine-woodland

The artifact root contains the Moraine first seam, macro, hunts, landmarks, neutral and dungeons-nine jobs. The builder guards their entire existing X/Z columns rather than only their solid voxels. It builds two disjoint native sparse jobs (frostwood_west and frostwood_east) plus a reproducible proof. The portably compiled dry region geometry contains exposed windthrow skeletons and 53 literal spruce trunks. The shared Anvil builder and material guard have **not** changed.

## Optional canopy, never part of dry region geometry

The current Anvil writer stores only the block's Name and does not preserve state properties. For this reason the persistent spruce crowns are supplied as a separate, inactive optional cosmetic datapack that contains only per-chunk manual functions, no load/tick hooks. Use only on a matching approved private copy after both exact woodland jobs and receipts are installed and verified. Commands require both staging scores, the correct loaded trunk/block and air at each leaf position; native persistent, non-waterlogged leaf placement may then be tested by an authorized reviewer. No jobs are installed or activated in this workflow. The optional pack is never joined to a portable terrain archive or called automatically. Its shape is intentionally layered and uneven. Actual Minecraft lighting, tree appearance, and any live native placement remain untested.
