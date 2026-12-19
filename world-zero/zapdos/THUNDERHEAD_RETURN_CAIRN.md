# Thunderhead Array: return cairn

A small backed survey cairn marks the bend from the outer ridge toward the
exit. Its ochre band is visible in the geometry from 17 approach positions,
while the lower stone arm follows the return grade rather than drawing the
player back toward the basin. This is a physical 10-block addition, braced
against existing rock, beside rather than on the approach path.

The exporter uses the exact current private rehearsal host. The cairn
preserves the 82 signed path positions and all 25 distances among the
guardian, outer return, turn, restore and road positions. No original
voxel is removed. Mojang's 1.21.1 offline reader accepted the altered
region: 37 chunks, 72 sections, 40,093 dry blocks. The other 36 packets
and 41 regions remain untouched.

```sh
python -B world-zero/zapdos/thunderhead_return_cairn.py \
  --host EXACT_7995EB60_PRIVATE_REHEARSAL_ZIP \
  --out NEW_CANDIDATE_PATH --server-jar PINNED_MOJANG_1_21_1_JAR
python -B -m unittest discover -s world-zero/zapdos -p test_thunderhead_return_cairn.py -v
```

Line-of-sight samples are measured on decoded blocks, not in a graphical
client. This private variant does not launch, install or activate anything.

The shared offline review now combines this cairn with Whiteout Roost's
threshold masonry. Both still target separate regions of the exact
7995eb6 archive. The official region reader accepted 136 chunks and all 81
archived entry-gate block checks were identical after composition.
There are 19 authored changes altogether. The review ZIP contains only the
two changed region files and a receipt, not a backup or live installer.
Nothing was activated; this is not drawn client footage or a walk.

    python world-zero/qa/compose_dungeon_wayfinding_review.py --host EXACT_ARCHIVE.zip \
      --out NEW_REVIEW.zip --report NEW_REPORT.json --server-jar MOJANG_1_21_1_SERVER.jar
