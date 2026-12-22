# Rushwater Siltbud — available/recovering visual prototype (OFF)

Rushwater's current signed source harvest uses the stock fern at
(945,69,596), above a moss block, with grounded native stand
(946,69,596); one shared stock per successful harvest, 700t recovery,
80t lease, two grades, no alternate native CMD. Both exact current
producer source and native stage witness source are pinned here. These
are source contracts, not an independent Anvil/chunk reevaluation.
Existing real stage geometry and harvest logic remain untouched.

This review proposes two recognizable original visual states for that
same resource. The available plant has a single pale-gold edible seed
bulb, rising stem and broad loose low-ground leaves matching the new
inventory motif. It is not a new stock or a field of separate nodes.
The recovering state retains a visibly rooted crown, pale cut stalk and
short green leaves, with no ripe bulb or reward representation.
The available state has 25 connected manually positioned rotated
cuboids, 0.831 block maximum height; recovering has 9 connected cuboids,
0.210 block maximum height. Both are independently grounded, fit within
the single block envelope, and use genuine Java/Blockbench UV parity,
the same small original atlas, and a separate isolated namespace.

Actual Blender studio views show a strong state contrast; the first
draft's narrow leaves were broadened perpendicular to their growth
direction. The source-facing view uses the relative signed east stand's
nominal eye position and a neutral studio slab. It does **not** depict
the actual Anvil neighborhood, moss texture, native collision or
occlusion. A real item/display or block integration would have to
independently preserve the exact native host, shared lease/stock,
protection, approach, and visual states without changing unrelated ferns.
No selector, pack registration, custom CMD allocation or actual node
mount is included. Prior Sootcap/Stormfern/Clay visual candidates stay
independent and are not overwritten.

```sh
python world-zero/art/rushwater-siltbud-node-review/build_review.py NEW_SOURCE_DIR
blender --background --threads 2 --python world-zero/art/rushwater-siltbud-node-review/render.py -- NEW_SOURCE_DIR NEW_RENDER_DIR
python world-zero/art/rushwater-siltbud-node-review/compose_board.py NEW_RENDER_DIR NEW_BOARD.png
python world-zero/art/rushwater-siltbud-node-review/test_review.py -v
python world-zero/art/rushwater-siltbud-node-review/verify_stock_codec.py \
 NEW_SOURCE_DIR EXACT_CLIENT.jar EXACT_SERVER_BUNDLE.jar EXACT_SERVER_LIBRARIES NEW_CODEC_PROOF.json
```

Three deterministic focused tests of source identity, single-solid
bounds/grounding, budless recovery, detached refusal, and exact model
rebuild. Official Java 1.21.1 parser accepted the two exact state models
(34 combined cuboids) and refused four invalid angle/extent controls,
using 30 exact bundled library bytes. No client/server boot or runtime
activation. Models are review-only artwork.
