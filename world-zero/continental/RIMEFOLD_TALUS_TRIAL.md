# Rimefold talus · optional native morphology review

The exact private Rimefold Basin leaves a straight dark seam along its south
edge. Two small, intentionally separate scree shoulders let it meet the old
landform without flattening the gap into a platform: 385 east columns and 83
west columns, 468 in total. The west inner lobe was not built. The east tip
was pared back 17 surveyed columns to avoid a manufactured cliff. A two-to-five
block drop from the original rim and an exclusion radius of two cardinal
blocks around the existing trails preserve those trails as the route choices.

This is a local geometry trial, not a runnable world or a default upgrade.
Only blank Articuno columns from the pinned read-only survey can be filled.
Every existing voxel is preserved, and unmodified native chunk packets are
copied literally. Both shoulder envelopes, the complete per-X survey, and
the two exact input archives and mask must match the pinned values. The check
confirms the original route headroom and all 15 reversible local step-graph
distances among both contacts, both junctions, and the two trail midpoints.
It does not prove absence of shortcuts everywhere, native player movement,
or visual quality in the Minecraft client.

From the repository root, place the three inputs in `review-input/` and use
a fresh output directory. The trial and audit archive names must be new and
distinct. Nothing is applied or mounted by these tools.

```sh
mkdir review-rimefold-talus
python -B world-zero/continental/rimefold_talus_trial.py \
  --baseline review-input/ORIGINS-Private-Reviewed-Six-Rehearsal.zip \
  --candidate review-input/Rimefold-Basin-Private.zip \
  --mask review-input/Continental-Masks.json.gz \
  --out review-rimefold-talus/Rimefold-Talus-Trial.zip \
  --audit-out review-rimefold-talus/Rimefold-Talus-Anvil-Audit-Input.zip \
  > review-rimefold-talus/Talus-Proof.json
```

The geometry-only audit input contains the same changed region bytes as the
trial. Decode it without a server using local Java 21 and the pinned Mojang
1.21.1 bundle:

```sh
python -B world-zero/qa/verify_anvil_with_minecraft.py \
  review-rimefold-talus/Rimefold-Talus-Anvil-Audit-Input.zip \
  --java "$JAVA21" --server-jar "$PINNED_MOJANG_JAR"
```

The reviewed exact trial had region SHA-256
`ecaf6e975a189ce6990ac8e2626c71bd4ad0d120b10b970b02d86c12be6e0ed8`.
Mojang's RegionFile/NBT/block-state decoder read 171 chunks, 315 sections,
and 180,829 dry blocks without starting the game. The separate offline map
comparison is cartographic relief, not a Minecraft screenshot. No renderer
or assets are added to the normal atlas or build.
