# Lockbank Freight and Redwash Quarry

Two authoring proofs share the continental scale with **Moraine Shelf Seam**; each has actual sparse voxel columns, traversable path and an optional side approach. Neither relocates any Lab or inserts content into an active map.

| Seam | Through walk (four-neighbor block steps) | Start → end | Side endpoint | Part of terrain |
|---|---:|---|---|---|
| Lockbank Freight (Zapdos) | 229 | (1297,69,294) → (1519,70,287) | (1398,67,318) | Low winding bank path, raised freight crossing, L-shaped clay loading recess |
| Redwash Quarry (Moltres) | 281 | (-1202,103,554) → (-1397,120,640) | (-1325,109,584) | Ascending quarry road, exposed basalt/tuff/calcite/terracotta beds, cut-side mineral branch |

The Lockbank geometry checker mounts 4,144 water voxels in the retained river and verifies a walkable dry bridge above it. Its water has solid or water below and on every horizontal side, no overlap with the dry work. The dry native job intentionally does not install water: the retained-water JSON is a separate offline geometry asset, not approved server input and not a claim of flowing in-game physics. Redwash is entirely dry. Clay/calcite samples are terrain landmarks only, not collecting or economy content.

```sh
python3 world-zero/continental/continental.py --out build/continent
python3 world-zero/continental/freight_and_outwash.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/test_freight_and_outwash.py build/continent/Continental-Masks.json.gz
```

The two jobs are individually selected and mask-bound. They are not intended to be concatenated or installed together as an active map. Both remain private-test/dormant.
