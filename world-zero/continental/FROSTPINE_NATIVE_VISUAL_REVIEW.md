# Frostpine native visual review

These optional offline tools accept only the exact Reviewed Six geometry
archive with SHA-256 `c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664`.
They never edit that input, copy a region into a saved world, spawn anything,
or mount or start a game. Use the source tree with the existing
`frostpine_deadice_fan.py` and offline Anvil helpers. The rendered panels are
maps and voxel cutouts, not Minecraft screenshots. Python rendering needs
Pillow and DejaVu fonts at the paths in the scripts.

From the repository root, place the exact review geometry in `review-input/`
and use a new output directory:

```sh
mkdir review-frostpine
GEOMETRY=review-input/ORIGINS-Private-Reviewed-Six-Geometry.zip
python -B world-zero/continental/render_frostpine_review.py \
  --world-zero world-zero --geometry "$GEOMETRY" \
  --out review-frostpine/Frostpine-Deadice-Fan.png > review-frostpine/Map-Proof.json
python -B world-zero/continental/frostpine_canopy_trial.py \
  --world-zero world-zero --geometry "$GEOMETRY" \
  --out review-frostpine/Frostpine-Canopy-Trial.zip \
  --audit-out review-frostpine/Frostpine-Canopy-Anvil-Audit-Input.zip \
  > review-frostpine/Canopy-Proof.json
python -B world-zero/continental/render_canopy_comparison.py \
  --world world-zero --review world-zero/continental/render_frostpine_review.py \
  --geometry "$GEOMETRY" --trial review-frostpine/Frostpine-Canopy-Trial.zip \
  --out review-frostpine/Frostpine-Canopy-Before-After.png
```

The overview plots the exact two dry paths between their existing contacts
and the shared outlook. It shades existing height and block materials only;
blank terrain is left blank. The canopy trial changes five existing crowns,
not terrain, trunks or trail columns. Its whole-region roundtrip checks leaf
state properties and exact chunk inventory; every untouched packet remains
byte-identical. The leaves remain above the unchanged native ground clearance
and outside the two paths, with the same calcite outlook first-hit ray.

The private trial archive is not a runnable world. The separately emitted
geometry-only audit archive is an input to the existing native decoder, not
a proof by itself. To actually audit, supply a local pinned Java 1.21.1
Mojang bundle and Java 21 executable, without starting the game or server:

```sh
python -B world-zero/qa/verify_anvil_with_minecraft.py \
  review-frostpine/Frostpine-Canopy-Anvil-Audit-Input.zip \
  --java "$JAVA21" --server-jar "$PINNED_MOJANG_JAR"
```
