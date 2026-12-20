# Blackglass Cradle Crane (review only)

The dry L6 Hoist Cradle previously looked like an empty dark chamber from the
calibration approach. This one candidate gives it believable fixed equipment:
two deepslate guide rails physically strapped to the original solid stone
ceiling, a transverse copper drum carriage, and a raised andesite drawhead.
The dark rails read as structure; warm copper marks hardware rather than
implying lava, live machinery or a new control. Nothing switches on and no
puzzle, guardian, reward or equipment policy changes.

The late V1 archive is pinned exactly. The room straddles the boundary at
Z=2048: both archived regions participate in movement and clearance checks.
Only r.-3.3.mca changes. Exactly 45 new full blocks, zero replacements, all
unaffected chunk packets unchanged, and no changed approach region. All
59,096 original dry movement distances and every original movement edge
remain unchanged. 386 signed path samples, 1,724 protected cells, and all 15
sampled physical support hits for the five opt-in controls remain unchanged.
With all three existing main approach chokes disabled for proof, independent
dry returns to the return mouth stay 53 / 97 / 113 edges. These measurements
end at the mouth and exclude the exterior approach to the milestone.

Mojang offline reader 1.21.1: 336 chunks, 626 sections, 390,387 dry blocks over
both regions. Byte-identical archive rebuild. Six native geometry tests
including four rejecting altered geometry. Purposely not installed.

The matched stock-texture renders use exact native geometry, with identical
artificial studio lighting before and after. Three real standing positions:
gallery arrival, weighing stand and return approach. The assembly reads as
connected suspended machinery; the old chamber walls remain dark and plain.
This is not an actual in-game light or aesthetic signoff. No live client
launch or opening a server. Keep OFF.

Run from `world-zero/` with the review archive and existing sparse inputs:

```sh
b=/path/to/exact-review-inputs
j="$b/terrain/dungeons/blackglass"
p="$b/ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip"
python3 -B continental/blackglass_cradle_crane.py "$p" \
  "$j/Blackglass-Hoist-L6-Sparse-Job.json" "$j/Blackglass-Hoist-L6-Proof.json" \
  "$b/terrain/continent/Continental-Masks.json.gz" /tmp/crane.zip --codec /tmp/crane-codec.zip
BLACKGLASS_NATIVE_TEST="$b" python3 -B -m unittest discover \
  -s continental -p test_blackglass_cradle_crane.py
python3 -B qa/verify_anvil_with_minecraft.py /tmp/crane-codec.zip --server-jar /path/to/pinned.jar
blender -b --python-exit-code 1 --python art/render_blackglass_cradle_crane.py -- \
  "$p" /tmp/crane.zip /path/to/stock-client.jar /tmp/blackglass-crane-review
```
