# Rootweave Shears curved bypass 3D candidate (OFF)

The exact existing Tier II CMD 423274 remains an owner-qualified, private
OFF identity. This separate candidate is a model/art study, not a new item,
resource pack, selector, runtime registration, tool upgrade, or harvest
provider. The original 22-cuboid X-shaped model and prior icon are unchanged.

The new Rootweave review has a long swept blade and separate shorter
counter jaw rather than a symmetric X. The curved shape is formed from
a manually positioned series of rotated cuboids with local pivots,
tapered tip, pale bevel, rear/front washer and bronze spindle.
Rootwood grips have a continuous bent path and load-bearing steel tangs.
Each solid piece is connected by actual positive-depth oriented-box
intersection; no floating decorative piece. Six original 8px material
swatches, face-dependent value groups and a 64px atlas keep the model
editable and Minecraft-like. The model includes separate mirrored
first/third person and GUI, fixed, ground display definitions. Java and
Blockbench UVs, name, transforms and embedded texture agree.

The prior model studio picture is a real render of the previous exact
geometry. Earlier curved drafts showed black triangular artifacts at
overlapping coplanar faces and a blunt cross-shaped tip. The final solid
model rejects overlapping coincident front/rear planes and removes these
visible artifacts. Four actual offline orthographic Blender views and
16px studio projections make the new silhouette visible. The tip still
has blocky stepped planes; at 16px it can be read as generic curved
pliers rather than a specific secateur. No client graphic or hand view
approval is asserted. The separately authored Rootweave 32px icon study
and this model use a congruent curved jaw direction, open rootwood handles
and brass pin; both remain unmounted candidates.

The official native client model JSON parser accepted all 32 exact
elements and independently refused unsupported angle and out-of-bounds
extent fixtures using pinned 1.21.1 client and server bundle and 30 exact
server-shipped library bytes. No graphical client/server boot took place.
Three strict deterministic geometry/model tests cover connectivity,
Blockbench/Java UV parity, opaque texture identity, mirrored poses,
invalid angle/extent, detached part and coplanarity refusals.

```sh
python world-zero/art/rootweave-curved-model-review/model.py NEW_SOURCE_DIR
blender --background --threads 2 --python world-zero/art/rootweave-curved-model-review/render.py -- NEW_SOURCE_DIR NEW_RENDER_DIR
python world-zero/art/rootweave-curved-model-review/test_review.py -v
python world-zero/art/rootweave-curved-model-review/verify_stock_codec.py \
  NEW_SOURCE_DIR/rootweave_curved.json EXACT_CLIENT.jar EXACT_SERVER_BUNDLE.jar EXACT_SERVER_LIBRARIES NEW_PROOF.json
```

To recreate the comparison, first render the earlier exact
`art/rootweave-shears-review` model using its existing scripts; then run
`compose_board.py OLD_RENDER_DIR NEW_RENDER_DIR NEW_BOARD.png`.
