# Windfold Grove — East Thunderhead woodland, review OFF

A connected lower-wind woodland on the Zapdos side of the new dry
substrate. The east entry opens between a broken runnel rock shoulder
and two windward tree clusters. The trail narrows into a protected
lower glade backed by taller trees, then gains the upper flank along
a sparse stone-and-flag-tree shoulder. It does not introduce a new
settlement, loot, profession node, quest, portal, or gate.

The x/z review box spans 241×135 block columns; the measured marked
centerline takes 291 ordinary one-block-or-less steps with +27 blocks
of net elevation. There are 1,124 protected tread-and-shoulder cells
and 433 intentionally open glade columns. Stones are not placed
along a regular interval. Each of the 46 tree anchors, height and
crown sizes, lean directions, lower branches and architecture is
hand keyed. Three crown architectures span eight heights; persistent
spruce needles, clustered moss-supported undergrowth, asymmetric
root toes and irregular strata keep the woodland distinct from a
repeating stock spruce brush.

The compiler adds 9,059 occupied voxels (including 508 thin plants),
updates 846 distinct existing caps, and touches only 64 exclusively
new-substrate chunks in two exact native regions. No pre-substrate
authored voxel is changed, nothing is removed, and the Galespine seam
packets are byte-identical to the previous build. Detached leaves
found at three crown clipping points are pruned. The selected trail
keeps at least three clear blocks over its tread. The independent
proof replaces affected one-floor columns with exact multilevel
masks so the lower forest walk remains walkable in the audit rather
than being collapsed onto canopy tops. All 42 signed distances to the
21 existing destinations are unchanged. From Galespine Pasture the new
entry, glade and upper shoulder are respectively 1,665, 1,548, 1,480
dry graph edges away.

Matched standing-eye stock-textured review shows real foliage depth,
an open glade and an upper stone cut. Leaf and herb imagery uses
verified vanilla texture bytes; thin plants are crossed review planes.
Neither a shader preview nor a geometry-only dry route model is an
in-game client approval. The woodland is bounded by more raw substrate
and stays off pending visual and multiplayer review.

```sh
python3 -B world-zero/continental/zapdos_windfold_grove.py \
  --inherited EXACT_LATE_REVIEW.zip --source EXACT_DETACHED_ZAPDOS.zip \
  --parent EXACT_ZAPDOS_ECOLOGICAL.zip --out WINDFOLD_DO_NOT_INSTALL.zip
python3 -B world-zero/qa/verify_windfold_grove.py EXACT_LATE_REVIEW.zip \
  EXACT_ZAPDOS_ECOLOGICAL.zip WINDFOLD_DO_NOT_INSTALL.zip EXACT_LATE_ROUTES.json
python3 -B world-zero/qa/verify_anvil_with_minecraft.py WINDFOLD_DO_NOT_INSTALL.zip \
  --server-jar EXACT_MOJANG_1_21_1.jar
blender -b --python-exit-code 1 --python world-zero/art/render_windfold_grove_eyes.py -- \
  EXACT_ZAPDOS_ECOLOGICAL.zip WINDFOLD_DO_NOT_INSTALL.zip EXACT_STOCK_CLIENT.jar EYES_FOLDER
```

Exact published-as-review archive SHA256:
`ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467`.
