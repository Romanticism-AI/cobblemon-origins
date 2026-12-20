# Cinderline Quarry — Dead Kiln refractory bank

The existing final chamber had hanging exhaust flues but a blank north
wall. The proposed interior art makes the chambers of the old furnace
recognizable from the entry, combine control and southern return approach.
A taller central refractory throat sits between two maintenance vents,
with overhead corbels/exhaust ribs and three flush dark ash-delivery
tracks. It is an environmental landmark, not a switch, pressure plate,
functional heat hazard or extra combat objective. The cyan return stays
separate and unchanged.

The native overlay adds 31 overhead relief blocks and re-faces 70 specific
old solids. It retains every other voxel and every untouched packet. The
compiler checks the exact reviewed Cinderline sparse job and proof against
the existing native region before it recognizes any material. It then
checks all 20,852 original reachable stance distances, 325 protected
control/fixture cells, signed main and return floor/headroom, the three
reciprocal physical escapes, two prior kiln-flue sightlines, all 13 cyan
return beacon rays, and the separate Lost Return Survey gauge and cyan
trace. None of them changed. Three new kiln mouths are visible from each
of the existing review angles. Mutations into the combine control, guardian
staging or actual return path are rejected. No Cobblemon form is selected
or spawned; no puzzle code, roster, loot, profession rewards or gates
are changed.

```sh
python3 -B world-zero/moltres/dead_kiln_refractory.py EXACT_LATE_REVIEW.zip \
  Cinderline-Quarry-L3-Sparse-Job.json Cinderline-Quarry-L3-Proof.json \
  Continental-Masks.json.gz DEAD_KILN_REVIEW.zip --codec DEAD_KILN_CODEC.zip
python3 -B world-zero/moltres/test_dead_kiln_refractory.py EXACT_LATE_REVIEW.zip \
  Cinderline-Quarry-L3-Proof.json DEAD_KILN_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py DEAD_KILN_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_dead_kiln_refractory.py -- \
  EXACT_LATE_REVIEW.zip DEAD_KILN_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

The exact stock sea-lantern material uses its first animation frame.
Matched Blender cameras use studio point-light proxies at the actual
fixed native lamp coordinates. These are not Minecraft client screenshots
or actual game light levels. Keep unmounted, without any server launch.
