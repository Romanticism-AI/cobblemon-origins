# Thunderhead Lee Catchment: erosion review V2 (OFF)

An optional material and relief study of the existing dry catchment.
Twelve placed rock ribs interrupt the former moss planes. The lee trough
has five staggered scours with raised tuff/gravel shoulders; finite
aggregate lenses interrupt the exposed beds without continuous stripes.
Clay follows the low thread, while residual moss and new rooted ferns
concentrate on shaded benches. This does not place water or resource nodes
and leaves the existing spruce stands and stone deflector in place.

The exact V1 compiler, archive and defaults are unchanged. V2 adds no
columns to V1. It reshapes 21,268 previously authored columns by at most
four blocks down or five up. All old occupied columns, 41 other Anvil
regions, and 14,665 V1 columns around the signed routes, deflector and
groves remain literal. The 594 signed stances, 235/161-step access to the
clay reach, and 196-step road tie distance are retained. The independent
21-waypoint campaign graph checks all three realms without changing any
V1 milestone distance.

From the repository root, with exact held V1 and Scoria comparison
archives and the pinned continental mask:

```sh
python3 -B world-zero/zapdos/thunderhead_lee_material_v2.py \
  --base EXACT_SCORIA_MATERIAL_V2_COMPARISON.zip --v1path EXACT_LEE_CATCHMENT_V1.zip \
  --mask-path Continental-Masks.json.gz --out NEW_LEE_EROSION_REVIEW.zip \
  --proof NEW_LEE_EROSION_PROOF.json
python3 -B world-zero/qa/verify_anvil_with_minecraft.py NEW_LEE_EROSION_REVIEW.zip \
  --server-jar PINNED_MOJANG_1_21_1.jar
python3 -B world-zero/zapdos/test_thunderhead_lee_material_v2.py \
  --base EXACT_SCORIA_MATERIAL_V2_COMPARISON.zip --v1path EXACT_LEE_CATCHMENT_V1.zip \
  --mask Continental-Masks.json.gz \
  --prior world-zero/qa/evidence/Extended-Scoria-Material-V2-Routes.json \
  --receipt world-zero/qa/evidence/Thunderhead-Lee-Erosion-V2-Offline.json
```

**Visual hold.** Same-position stock-textured eye rays show a broken
stone/moss slope and a more legible terraced wash. The broad clay bottom
still reads mostly gray in the signed low view, and the deflector
remains poorly legible from ordinary approach lines. The comparison
does not represent Minecraft client lighting, fern geometry, or a
live visit. Do not install V2 or substitute it for exact historical
Twelve Fields or the separately reviewed V1. No native play, fluids,
encounters, rewards, or resource extraction were tested or enabled.
