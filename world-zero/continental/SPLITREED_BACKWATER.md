# Splitreed Backwater: separate private Zapdos terrain

A 9,636-column irregular flood splay south of the old freight bank. Two shallow, split clay threads wind around a tuff bar below a separate basalt lee with five dry, hand-positioned stunted spruce shrubs. This adds no fluid, nodes, mobs, signs, XP, armor, packs, save, or default-world change.

| Dry approach | Old feet | Empty join before build | Authored centerline to saddle |
|---|---|---|---|
| Clay Rill | (883,74,628) | (883,74,629) | 120 moves |
| Basalt Lee | (976,76,652) | (976,76,653) | 103 moves |

The centerlines join only at (924,71,703) and rise/fall at most one block per move, with three clear blocks on each tread. A collision-and-support graph finds both returns and 9,612 reachable new standings; it finds sixteen direct four-neighbor old/new edges, all within the two designated tie windows. This is not an assertion that players cannot leap elsewhere, that visual wayfinding has passed, or that a real client walked the field. The split drain accounts for 1,484 modeled columns on 57,851 new voxels. The closest new column is over 18 blocks from any of the named old stand/landmark coordinates reviewed in the survey.

Only `r.1.1.mca` changes relative to the reviewed six-region input. 119 old chunk packets and the timestamp sector remain byte-identical, and every block in the remaining ten changed old chunks is retained. Exact candidate adds 42 chunks and does not write any previously occupied column. The untouched old route graph still exists; it is not relaid or re-pinned. Five spruce shrubs use persistent, dry leaf states, scoped only to this new region decoder.

```sh
python world-zero/continental/splitreed_backwater.py \
  --geometry "$EXACT_SIX_GEOMETRY" --mask "$CONTINENT_MASK" \
  --java "$JAVA_21" --server-jar "$MOJANG_1211_BUNDLE" \
  --output "$OUT/Splitreed-Geometry.zip" --overlay "$OUT/Splitreed-Region.zip" \
  --proof "$OUT/Splitreed-Proof.json"
ORIGINS_SPLITREED_GEOMETRY="$EXACT_SIX_GEOMETRY" ORIGINS_SPLITREED_MASK="$CONTINENT_MASK" \
  python world-zero/continental/test_splitreed_backwater.py
```

The pinned Mojang RegionFile / NBT / block-state codec independently decoded the geometry-only package: 4,279 chunks, 8,395 sections, 4,703,110 dry blocks. No server is started. A second build must produce byte-identical geometry, region overlay, and proof. Do not use the result as a launch input, update a launch allowlist, or describe it as verified in Minecraft.

### Scoped native traversal

The same exact additive region passed a 366-edge vanilla Java 1.21.1 loop
with an ordinary Zapdos Rogue: 169 outbound (49 on the old bank, 120 on clay)
and 197 return (103 on the basalt lee, 94 on the original road). All edges
were grounded with 22 ordinary jumps and eight server-confirmed standings.
There was a single disclosed setup placement before the route, no forced
correction during it, unchanged profile/inventory, room and survey gates
still OFF, and a clean save of all dimensions. Native receipt SHA-256:
`ae953ddba9b4e3faa1a0fd2fd08a3f78b0d9aa1c1c663ba5dbb08b5f293fac44`.
The private native wrapper is
`world-zero/qa/gameplay/test_splitreed_native.sh`. This establishes traversal,
not graphical quality, ecological activation, or Cobblemon behavior.
