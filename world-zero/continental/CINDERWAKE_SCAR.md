# Cinderwake Scar — Moltres dry terrain, OFF

An authored erosion cut east of the Rhyolite/Embercrust bank. An
irregular run of 16 transverse stations cuts through the new
substrate rather than painting a gully onto it. The western ash head
widens into a dark dry scour; southern stone ribs overhang the view
from the longer northern path. Interleaved buttresses are separately
placed and angled rather than mirrored around the drainage floor.
Six individually anchored, sparse wind-shaped scrub trees and small
sheltered plant areas mark terrain transitions. There is no fluid lava,
block ticking, gatherable, battle provider or installation.

- 213-block longitudinal span; 259 independently decoded dry foot
  steps along the existing northern grade plus one step from the
  trusted Embercrust–Rhyolite bank stance.
- 3,338 genuinely cut columns (up to nine blocks down), 1,611
  raised rim columns (up to fifteen blocks above local terrain),
  10,671 new voxels, and 12,987 removed new-substrate voxels.
- Only 41 already-new native chunk packets in `r.-1.4` and `r.-2.4`
  change. All underlying pre-substrate packets and all exact compiled
  Rhyolite, Embercrust Lee, and Oxide Cut workface packet supports are
  byte-preserved. The native route graph preserves all 42 signed distances
  to the 21 existing destinations. The native archive rebuilds exactly;
  Mojang Anvil/registry decoded all 41 affected packets. The candidate does not change the separate current
  integrated package or any world runtime.

**Visual hold.** The new geology reads at standing eye as a genuinely
different deep landscape, but the exposed pale/terracotta junctures
on some buttresses appear too continuous. Keep the scene in review
for more broken secondary scree before release. The matched stock
images are Blender reconstructions of exact native voxel faces with
pinned texture bytes, not a client screenshot.

```sh
python3 -B world-zero/continental/cinderwake_scar.py \
  EXACT_LATE_REVIEW.zip AUTHORED_HABITAT_FRONTS_ALL_OFF.zip CINDERWAKE_OFF.zip
python3 -B world-zero/qa/verify_cinderwake_scar.py EXACT_LATE_REVIEW.zip \
  AUTHORED_HABITAT_FRONTS_ALL_OFF.zip CINDERWAKE_OFF.zip EXACT_LATE_ROUTES.json --codec-fixture CINDERWAKE_CODEC_ONLY.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py CINDERWAKE_CODEC_ONLY.zip \
  --server-jar EXACT_MOJANG_1_21_1.jar
python3 -B world-zero/qa/verify_cinderwake_scar.py EXACT_LATE_REVIEW.zip \
  AUTHORED_HABITAT_FRONTS_ALL_OFF.zip CINDERWAKE_OFF.zip EXACT_LATE_ROUTES.json
blender -b --python-exit-code 1 --python world-zero/art/render_cinderwake_scar.py -- \
  AUTHORED_HABITAT_FRONTS_ALL_OFF.zip CINDERWAKE_OFF.zip EXACT_STOCK_1_21_1.jar EYES_FOLDER
```

Exact geometry-only candidate:
`37c9f154cfb1b89068d0d8f95743dbb23b6fecdbe5aa62457be13eb6c8d9c171`.
