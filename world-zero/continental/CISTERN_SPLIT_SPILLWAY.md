# Cistern Outwash: optional Split Spillway alternate

This is a geometry-only alternative to the exact privately walked Cistern
Outwash. It does not supersede that receipt, modify the launch fixture, or
supply any runtime or water. Keep the original ZIP frozen.

From the repo root, use pinned copies of the Reviewed Six rehearsal, the
Continental Masks and original Cistern Outwash; choose a new output folder:

```sh
python world-zero/continental/cistern_split_spillway.py \
  Reviewed-Six-Rehearsal.zip Continental-Masks.json.gz \
  Cistern-Outwash-Private.zip new-spillway-build
python world-zero/qa/verify_anvil_with_minecraft.py \
  new-spillway-build/Cistern-Split-Spillway-Anvil-Audit.zip \
  --java /path/to/java21 --server-jar /path/to/pinned-mojang-1.21.1.jar
```

The build pins all three inputs, retains all old- and signed-route columns and
compares the full decoded voxel map to the intended change set. The two
feathered shoulders add 429 and 322 columns. The low-route apron cuts through
the Outwash-only masonry on a diagonal of two distinct piers into the clay
bed. No old blocks or signed route floors/headroom changed. All 683 signed
route edges still satisfy reciprocal geometry. All 4,532 new voxels are
face-grounded; the local weir edit also removes 54 and replaces 23 voxels.

The widening permits off-trail movement: shortest dry geometry distances to
the lower fork can be 10 blocks shorter, and west contact to the upper fork
is 18 blocks shorter. The two prior Emberwell-to-contact routes and the
fork-to-fork shortest distance are unchanged. This is not a native gameplay
test. The intervening cut stays open; the far authored cut edge is unchanged.

Expected private ZIP:
`c8b93c5202f5ff5a49c4664ebb572edc689207584079854a6c00b37fb973498d`.
Expected native region:
`ddc126b0ed629f57e8c65cffb4c43e0178d7a30293809459212933661499400a`.
Both packaged outputs reproduced byte-for-byte. Mojang's offline decoder
read 205 chunks, 365 sections and 235,743 dry blocks.
