# Fulgar Runworks — Conductor Court Ground Bus canopy

The real raised inspection walk was almost uniformly gray. Optional text
labels did all the work of distinguishing the two adjacent ports. The
candidate adds a physical static cue directly over those exact columns:
a cool terracotta conductor carried from the Ground Bus across the dry
freight pit, with two visible inspection lamps, and a short capped warm
bypass on the opposite side. The two shapes intentionally do not mirror
each other. Copper/stone hangers attach to exact old roof cells.

This is an environmental study, not an electrical hazard, live mechanism,
new interaction, altered hint, or guardian. The existing blue Ground Bus
and red Live Bypass display text is unchanged and still governs the
independent optional inspection when that separate pack is used.

Exactly 29 dry blocks are added. No existing voxel, player support,
station roof witness, hitbox clearance, display origin, physical label
sight path, route, quest, or loot is changed. Old road and chamber checks:

- 17,283 old reachable stances and all corresponding directed next steps
  from Conductor Court are unchanged.
- 1,147 protected cells and 269 signed track samples are undisturbed.
- With middle freight temporarily obscured for the offline proof, the high
  and low alternates remain reachable from Load Bay at 29 and 31 dry
  edges; the release threshold variation remains 50.
- With the encounter entrance filled in the offline proof only, the
  genuine rear road exit still takes 87 dry steps.
- The real four optional port eye/clearance checks pass; placing an
  obstruction at Ground Bus, Live Bypass, release or the service exit fails.

```sh
python3 -B world-zero/continental/fulgar_bus_canopy.py EXACT_LATE_REVIEW.zip \
  Fulgar-Runworks-L6-Sparse-Job.json Fulgar-Runworks-L6-Proof.json \
  Continental-Masks.json.gz FULGAR_CANOPY_REVIEW.zip --codec FULGAR_CANOPY_CODEC.zip
python3 -B world-zero/continental/test_fulgar_bus_canopy.py EXACT_LATE_REVIEW.zip \
  Fulgar-Runworks-L6-Proof.json FULGAR_CANOPY_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py FULGAR_CANOPY_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_fulgar_bus_canopy.py -- \
  EXACT_LATE_REVIEW.zip FULGAR_CANOPY_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

The matched stock Blender views use the first stock sea-lantern frame,
neutral studio fill present on both versions, and point proxies at genuine
native lamp positions. Nothing here tests the actual client eye, ambient
lighting, native clicks or combat. Keep the geometry-only bundle unmounted.
