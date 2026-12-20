# Iceglass West Fan (OFF)

A second dry access from the retained road near **Iceglass Relay**,
not another connection to Whiteout or to the first sill's terrain.
The new path follows the existing white calcite apron toward bare
andesite on the opposite bank. Five central passing lanes grade up
two blocks over four to five horizontal steps. The left apron tapers
early; the right gravel shoulder follows the widening native notch.
These are 18 central tread columns and 33 individually placed
shoulder columns, with tuff and pale calcite lenses rooted into the
newly filled bank. No prior occupied column is repainted or filled
underneath, and both original sill chunk packets remain byte-identical.

The first and second landings connect different Articuno top-surface
components, respectively 656,837 and 211,177 columns. Both arcs touch
the retained campaign graph, yielding 868,014 reachable **substrate
top columns**, or 868,135 including the two new sets of checked sill
footing. Neither figure counts approved encounters or a finished realm. The remaining
7,927 are isolated or above the assumed one-block walking gradient.
None of the distances from the two existing roots (kingdom sanctuary
and Archive) to the 21 signed waypoints changes. The bridge is an
optional side access, not a progression shortcut or milestone gate.

From the repository root:

```sh
python3 -B world-zero/continental/iceglass_west_fan.py \
  --first EXACT_FIRST_SILL.zip --late EXACT_LATE_REVIEW.zip --out NEW_TWO_TIES_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py NEW_TWO_TIES_REVIEW.zip \
  --server-jar PINNED_MOJANG_1_21_1.jar
python3 -B world-zero/qa/verify_iceglass_west_fan.py \
  --geometry NEW_TWO_TIES_REVIEW.zip --first EXACT_FIRST_SILL.zip \
  --source EXACT_MATCHED_ARTICUNO_MOLTRES.zip --late EXACT_LATE_REVIEW.zip \
  --prior EXACT_LATE_REVIEW_ROUTES.json
python3 -B world-zero/continental/test_iceglass_west_fan.py \
  --first EXACT_FIRST_SILL.zip --late EXACT_LATE_REVIEW.zip
```

**Visual hold.** Matched stock-textured rays show the new stone fan
from the old approach; from the far bank the rejoining line remains
understated and the large substrate cuts still lack finished detail.
This is not a Minecraft screenshot or a player traversing the seam.
The exact combined archive is an offline native geometry comparison,
not a playable save, and includes neither optional Zapdos/Moltres ties
nor live weather, encounters, resources, or activation. Do not treat
it as a replacement for historical Twelve Fields or install it.
