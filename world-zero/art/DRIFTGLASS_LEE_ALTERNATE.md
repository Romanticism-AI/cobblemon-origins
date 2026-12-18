# Driftglass Watch · private lee-shelter architectural alternate

The alternate replaces only the exact original Watch blocks that the pinned
Slatewake generator reconstructs. The dark stepped spruce shed roof is higher
on its enclosed east weather side and lower beside an exposed west measurement
shelf. Separate bent legs carry a branched sight frame and restrained copper
index. The sheltered east interior has one low chalk/chart surface. Stern and
bow roof ends project by different amounts, and cut-stone shoulders rise out
of existing exposed terrain beside the approach rather than starting a new
platform. No new terrain columns, drops, function or usable route is claimed.

The script checks exact source and prior Rimefold archive hashes, the
continent mask, the exact reconstructed source voxel inventory, all 1,007
route cells' original floor plus three air cells, both five-wide original
entry landings and four signed approach visibility rays. No pre-Slatewake
voxel can be changed. All high structure making up the alternate connects
by actual unit faces to retained ground. Changes are native Anvil roundtrip
verified in the existing strict reader, only four original packets rebuilt.

Run from repository root with the pinned inputs and a **new** output name:

```sh
python -B world-zero/art/build_driftglass_lee.py \
 --world world-zero --slatewake review-input/Slatewake-Basin-Region.zip \
 --rimefold review-input/Rimefold-Basin-Private.zip \
 --mask review-input/Continental-Masks.json.gz --out Driftglass-Lee-Private.zip
```

The frozen native walking candidate is not modified; no server or production
build reads this variant. The separate Blender evidence uses the same native
coordinates, stance heights, camera parameters and representative material
palette as the original. It is cartographic architecture QA, not actual
Minecraft footage, player accessibility, weather behavior, or gameplay.

The exact alternate region then passed independent Mojang 1.21.1 decoding:
397 chunks, 726 sections and 483,240 dry blocks. Region SHA-256
`0050bd2369b6c8409c921fdd8182fecbf1863e6dd0ebb31dd6202551156a6a54`.
This is not the Slatewake native gameplay fixture and must not inherit its
walking receipt.
