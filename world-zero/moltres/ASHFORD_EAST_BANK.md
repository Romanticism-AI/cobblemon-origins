# Ashford Channel — broader east bank, replacement study

This unmounted terrain changes the landscape around an existing 88-row
segment of Ashford Channel, south of Dove Gully, not the route or the
number of places on it. The old road toward Cinderline remains where it
is. A dry ash apron descends into a broad diagonal wash. On the far
side a single, irregular lava ridge follows twelve hand-set control
sections; a low south scree saddle makes the far side reachable without
a labeled trail or an artificial platform. Layers of tuff, basalt and
scattered oxidized surface breaks follow the shape of the bank.

Use **either** this wider study **or** the previous
[east shoulder](ASHFORD_EAST_SHOULDER.md) as a review, never both. The
two depend on the same unchanged original region bytes and occupy some
of the same columns. Neither is connected to default builds.

- 5,752 new columns with no edits to existing columns; 5,167 reachable
  from the old Ashford road in the conservative dry-voxel graph.
- 74,776 dry blocks and 586 voxel contacts to the older outside bank.
- All 253 signed dry route stances remain valid. Distances from nine
  old road checkpoints to every one of those stances (2,277) are exact.
- 19 of 20 previously empty sampled east-facing rays now reach new
  terrain without crossing an unbuilt column. This is not a proof of
  native client camera behavior, nor of a fully authored realm horizon.
- The old comparison window and additive candidate passed Mojang
  1.21.1's offline native reader: two regions, 65 chunks, 158 sections
  and 107,581 dry blocks. See the
  [exact offline receipt](../qa/evidence/Ashford-East-Bank-Offline.json).

**Visual HOLD.** A dual-dome prototype was rejected: it read as two
similar procedural mounds. At equivalent player-eye angles, the
replacement reads as one angular ridge and closes much of the empty
near field, but still looks bounded from the high rim. Looking in the
ordinary forward direction toward Cinderline changes little. Stock-texture
images are offline projections, not in-client screenshots. Keep this
study unmounted pending broader terrain and in-game review.

```sh
python3 -B world-zero/moltres/ashford_east_bank.py \
  --bundle EXACT_CANONICAL_GEOMETRY_OR_PINNED_TERRAIN_REVIEW_ZIP \
  --mask PINNED_CONTINENTAL_MASK --server-jar PINNED_MOJANG_1_21_1_JAR \
  --out NEW_DIR
ORIGINS_GEOMETRY=EXACT_CANONICAL_OR_PINNED_REVIEW ORIGINS_MASK=PINNED_MASK \
  python3 -B -m unittest discover -s world-zero/moltres -p test_ashford_east_bank.py -v
```

The file contains a **local offline comparison window**, not a replacement
region pack or saved game. No runtime, player, resource node, hunt, NPC,
spawn, or dungeon changes.
