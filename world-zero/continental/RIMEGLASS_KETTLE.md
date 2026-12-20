# Rimeglass Kettle — Articuno native moraine review, OFF

The low north bank beyond Iceglass Moraine Sill was an almost uniform
fall in elevation. This optional study gives it an eroded hanging
kettle: shell-shaped steepening at the east wall, a scalloped till
moraine and sparse sheltered conifers on the west toe, and short
separated areas of frozen shear at the bottom of several eroded
pockets. Bent cross sections are manually placed at measured terrain
coordinates. Blue and packed ice are native **solid** cap blocks,
not liquid water or a whole lake template. No fishing, extraction,
spawn, signs, client approval or live world.

- Independent native model: **233 dry edges** from the existing
  Iceglass sill to the local entrance, then **260 dry edges** along
  the protected slope approach and outwash terrace.
- The landform covers 4,515 genuinely eroded columns (up to 11 blocks
  below the inherited ground) and 5,107 moraine columns (up to 19
  blocks above). It includes 821 embedded frozen surface cells and
  seven anchored conifer forms. The accepted dry geometry adds
  40,624 and removes 20,927 voxels; net +19,697.
- Exactly 68 new packets in `region/r.-4.-5.mca` change. All
  54 other region members, including the separate Iceglass/Frostiron
  authoring region `r.-4.-4`, are byte-identical. Official Mojang
  native region/state readback exercises all 68 changed packets. The exact
  archive rebuilds byte-for-byte, and all 42 signed campaign distances
  to the 21 existing destinations are unchanged.

The stock camera pairs share exact world coordinates. The new
crest viewpoint has no equivalent standing support on the old raw
plane; its prior frame is intentionally the same camera in air.
Neither Blender imagery nor a support/headroom model proves a real
Minecraft client walk. A solid-ice-bed camera key is candidate-only
  because that stance would have occupied rock in the prior terrain.
  Ice pockets and asymmetric relief now read as distinct features;
  coarse moraine surfaces and bare horizon are still a visual HOLD.
  Use for review, not deployment.

```sh
python3 -B world-zero/continental/rimeglass_kettle.py \
  EXACT_LATE_REVIEW.zip EXACT_HABITAT_FRONTS_ALL.zip RIMEGLASS_OFF.zip
python3 -B world-zero/qa/verify_rimeglass_kettle.py EXACT_LATE_REVIEW.zip \
  EXACT_HABITAT_FRONTS_ALL.zip RIMEGLASS_OFF.zip EXACT_LATE_ROUTES.json \
  --codec-fixture RIMEGLASS_CHANGED_PACKETS_ONLY.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py RIMEGLASS_CHANGED_PACKETS_ONLY.zip \
  --server-jar EXACT_MOJANG_1_21_1.jar
python3 -B world-zero/qa/verify_rimeglass_kettle.py EXACT_LATE_REVIEW.zip \
  EXACT_HABITAT_FRONTS_ALL.zip RIMEGLASS_OFF.zip EXACT_LATE_ROUTES.json
blender -b --python-exit-code 1 --python world-zero/art/render_rimeglass_kettle.py -- \
  EXACT_HABITAT_FRONTS_ALL.zip RIMEGLASS_OFF.zip EXACT_STOCK_CLIENT.jar EYES_FOLDER
```

Exact optional dry geometry hash:
`dcc2ad04d20a5469435ea4e692f0c4dabe266127066f635f37e4afdc867676c4`.
