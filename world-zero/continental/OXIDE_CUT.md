# Oxide Cut — dormant Moltres workface

A continuous volcanic fault face on the western saddle shoulder. Pale
calcite and iron-colored terracotta trace the contact beneath a dark basalt
cap; low scree follows the wider bench. The other branch still leads toward
Embercrust Lee. No signposts, ore props, workshop, fake ruin, or artificial
gate was added.

- Upper Rhyolite Saddle → dry working stance (-684, 140, 2239): 31 blocks.
- Working stance → separate shoulder respite: eight dry, reversible steps.
- Upper saddle → Embercrust Lee stance: previous shortest distance still 32.
- Reserved east-facing host slot: (-685, 140, 2239), supported by natural
  terracotta and backed by the authored calcite seam.

The physical slot is **empty** in the exported native region. The workface
accepts only the existing Tier 1 Miner commodity **Blackglass Copper**:
ordinary copper-ore host, Ashford Pick, raw-copper identity, no additional
currency or tier promotion. A hypothetical ordinary copper-ore cube is
checked **only in memory** to ensure future face placement would not block
the stand or change the den approach. No node registration, commands,
materials, prices, yields, XP, drops, grades, or inventory authority are
added. The hand-built terrain uses 1,129 added native blocks over 194
existing substrate columns without altering any previous voxel.

```sh
python3 -B world-zero/continental/oxide_cut.py EXACT_EMBERCRUST.zip \
  Continental-Masks.json.gz world-zero/profession_chains.json \
  world-zero/realm_harvest.py OXIDE_REVIEW.zip --codec OXIDE_CODEC.zip
python3 -B world-zero/continental/test_oxide_cut.py EXACT_EMBERCRUST.zip OXIDE_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py OXIDE_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_oxide_cut.py -- \
  EXACT_EMBERCRUST.zip OXIDE_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

The comparison is unmounted geometry for visual review. Rendered exact
stock imagery is not a live client visit or a gathering trial.
