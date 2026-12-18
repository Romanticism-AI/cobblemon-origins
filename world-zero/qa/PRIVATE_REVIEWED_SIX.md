# Private reviewed six-region terrain candidate

This is an OFF-by-default assembly of the previous exact Iceglass / Ashen
Crown / Galespine terrain triple with three separately reviewed terrain
sources: Frostpine Dead-ice Fan, Whiteout Lee Baffle and Ashford Shale Bench.
It is not a release, does not change the default world, and is intentionally
absent from the gameplay allowlists. No data pack (including optional puzzle
packs), entity, spawn rule, player progression, or level metadata is added
or replaced. No server is started.

```sh
python3 world-zero/qa/build_private_reviewed_six.py \
  --hosted HOSTED_865E --whiteout-source REVIEWED_STAGE33_1A81 \
  --triple EXACT_TRIPLE_REHEARSAL --triple-geometry EXACT_TRIPLE_GEOMETRY \
  --frostpine FROSTPINE_REGION_ZIP --frostpine-native FROSTPINE_NATIVE_JSON \
  --whiteout WHITEOUT_REGION_ZIP --whiteout-native WHITEOUT_NATIVE_JSON \
  --whiteout-approach WHITEOUT_ORIGINAL_SIGNED_APPROACH_JSON \
  --ashford ASHFORD_REGION_ZIP --ashford-native ASHFORD_NATIVE_JSON \
  --ashford-plan ASHFORD_ORIGINAL_BENCH_PLAN_JSON --overlays FIVE_EXACT_OFF_PACKS_DIR \
  --server-jar PINNED_MOJANG_1_21_1_JAR --java JAVA_21 --output NEW_REVIEW_DIR
```

The revised Whiteout source must differ from 865e in the single exact
pre-reviewed protocol document. The tool requires literal source and
candidate region hashes, exact previously reviewed terrain and native-walk
receipts, unique coverage of the six regions, and no replacements or
removals. It checks existing chunk blocks against the original level,
retains all non-target native packet bytes, and rejects a changed chunk in
any buffered geometry witness of the five exact overlay packs. It also
compares the real authored Frostpine trail, Whiteout exterior and interior
support/ray witnesses, and all Ashford retreat paths and pad cells against
the final geometry. The original 29 waypoint and signed Stormlee stances are
compared against 865e. It does not rerun comparative traversal distances for
the whole continent.

The output comprises an independently Mojang-decoded 42-region geometry ZIP,
a private dormant rehearsal ZIP, and a separate exact lineage report.
Archive output is deterministic. Native-walk evidence is from the three
standalone fixtures only, not a combined play run. Compatibility here is
voxel/anchor/codec evidence, not simultaneous activation, authenticated
Cobblemon interactions, live economic or dungeon acceptance, or visual
quality. Do not use the archive as a deployment or production world.
