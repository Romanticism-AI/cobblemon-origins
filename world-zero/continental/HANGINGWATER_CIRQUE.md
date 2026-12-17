# Hangingwater Cirque, Articuno 4–6

An above-treeline glacial field, not another Frostpine grove. The 165 × 159-block landform has a low blue ice wash draining toward the old road, a scooped-out terrace, and an uneven limestone and dark-rock headwall. Broad shoulders replace the narrow woodland trails; broken ice fins mark the higher routes. A natural receiver overhang and dry sheltered ledges provide footholds without building a false town or sanctuary. The tall terrain is traversed by a hand-graded switchback; the natural blue ice is off that walk.

| Interface | Existing native feet | New native feet |
|---|---|---|
| Wash Mouth | (−1732,111,−1603) | (−1731,111,−1603) |
| Snow Shelf | (−1712,112,−1639) | (−1711,112,−1639) |

Existing Hangingwater shelf anchor (−1746,123,−1608) stays unchanged, 49 and 71 old steps to the two contacts. The new path is a livable optional expansion, not a mandatory progression shortcut: the old contact-to-contact shortest path stays 56 steps and the new through-field route is 56 plus the two old/new steps. A low flow trench, raised switchback, lower sheltered receiver and high dry benches are independently walkable. The three eye checks cover the snow ledge, northern bedrock crown, and broken high serrac. No moving water, tags, spawns, harvest points, gimmick entities, or realm activation are created.

Run with the full approved canonical artifacts directory:

    python3 world-zero/continental/hangingwater_cirque.py       --mask /path/to/approved/continent/Continental-Masks.json.gz       --artifacts /path/to/approved --out build/hangingwater-cirque

Two dry sparse source jobs, accepted by the unchanged native sparse parser. The job generator protects every previous X/Z found in the supplied complete artifact tree, including all nine dungeons, the later Whiteout approach and the native Iceglass relay route. Optional repeated --guard accepts extra standalone jobs from other branches. Region readback is a separate offline proof using the existing Anvil writer and Mojang 1.21.1 reader. Do not replace existing region files with a partial export or install this as a terrain fix; merge source jobs into the approved composer. No server startup, EULA steps, or Minecraft-client sign-off.
