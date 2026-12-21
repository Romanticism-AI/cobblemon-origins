# Moraine Shelf final lee — V2 OFF candidate

Direct architectural review on the final sequential Zapdos successor `24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9`.
The earlier lee sibling's bed is buried in the later final terrain, so its voxel delta must never be merged or clipped. This intentionally re-authors an eastern tapered glacial woodland, preserving the exact earlier world, not a terrain overwrite.

Nine individually assigned spruce crown profiles shelter an irregular mixed snow/tuff glade and a small abandoned pitched-roof survey shelter, with a second independent trail connection. F027 Starly L3 bed is geometry only. Two retreat routes 40 and 55 dry steps. Chingling → bed → Moraine 719 + 1467 steps versus existing 1972 (+214 optional exploration). The survey lookout is 12 dry steps from observer. 2,292 new rooted columns, 2,228 reachable, 33,238 new blocks, 701 root contacts. No existing voxel changed, 165,689 old stance distances exact from each endpoint, 42 global signed routes exact, 54 unrelated regions exact. Root independently verified all 1,735 absolute condition occurrences / 1,217 unique predicates and 4,728 relative start/yaw samples plus 16 ray steps. Mojang 1.21.1 changed-packet read: 19 chunks, 55 sections, 64,214 dry blocks. V2 world and changed-only codec both reproduced byte-identically.

V1 was retained as a distinct rejected visual review, not hidden. V2 provides tree/shelter/glade identity but remaining flat snow terraces and unfinished skyline prevent visual approval. Candidate-only observer and shelter cameras were not valid old standing positions. Matched old north and south standing cameras use stock block textures. Neither renderer nor native codec is a Minecraft client.

Reproduce with:
```
python -B world-zero/continental/moraine_shelf_final_lee.py PARENT.zip MASK.json.gz CATALOG.json CANDIDATE.zip CODEC.zip
python -B world-zero/qa/verify_moraine_shelf_final_lee.py PARENT.zip CANDIDATE.zip SIGNED-ROUTES.json
python -B world-zero/qa/verify_anvil_with_minecraft.py CODEC.zip --server-jar SERVER.jar
```
The source pins exact parent, mask, catalog, candidate, codec and signed route proof. Evidence records distinct V1/V2 and exact camera receipts in `qa/evidence/Moraine-Shelf-Final-Lee-V2-Offline.json`. No install, runtime enablement, spawn, loot, profession or visual approval.
