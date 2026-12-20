# Thunderhead Split Crown (offline review only)

Thunderhead Basin's guardian originally stood against a shallow, bare rim.
The Split Crown makes the climax recognizable from the threshold as a ruin
whose two battered wings draw together without bridging the gap. The western
masonry is unequal, rooted in the original slope, and accented with interrupted
copper and dark yellow ceramic across the frontal face. The fracture leaves
the sky and the old rock behind it visible. It is scenery, not a new control,
active charge, Pokémon assignment, reward or barrier to the return route.

The exact historical late V1 archive and sparse room Job/Proof are pinned.
The builder adds 698 native blocks on existing authored shoulder columns,
replaces no solid old block, and checks every outside chunk packet byte.
It preserves the complete five-block-radius combat footprint, all 173 signed
main/high/lee/return samples and their distances, and 928 protected path and
control cells. All 30 sampled old role-anchor and approach first hits (clear or
pre-existing obstructions) are unchanged. These are static standing-eye
samples, not authentication, authored click logic or encounter testing.
The original independent dry return with the array portal manually blocked
in the proof is still 66 edges to the road. All three authored open-sky control
positions and the guardian preserve open sky.

Mojang 1.21.1 offline Anvil decoder passed 37 chunks, 74 sections and
40,781 dry blocks. The archive rebuilt byte-for-byte and all five tests
passed, including four rejected geometry mutations.

The old overall travel graph is **not** unchanged: the optional far-west
shoulder loses 110 old dry stance coordinates and adds 10 reachable new ones;
the changed coordinate envelope is confined to that shoulder. Both intended
mechanical approaches, the floor and the exit remain intact.

Render views use the exact source/candidate voxels, exact Minecraft stock
textures and identical synthetic storm daylight. They do not represent
Minecraft lighting or approval to install an art candidate. No server/client
launch, no native boss, runtime rewards or changed live mechanics.

From `world-zero/`, with the pinned review inputs available:
```sh
b=/path/to/exact-review-inputs
j="$b/terrain/dungeons/thunderhead"
p="$b/ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip"
python3 -B continental/thunderhead_split_crown.py "$p" \
  "$j/Thunderhead-Array-L10-Sparse-Job.json" "$j/Thunderhead-Array-L10-Proof.json" \
  "$b/terrain/continent/Continental-Masks.json.gz" /tmp/crown.zip --codec /tmp/crown-codec.zip
THUNDERHEAD_NATIVE_TEST="$b" python3 -B -m unittest discover \
  -s continental -p test_thunderhead_split_crown.py
python3 -B qa/verify_anvil_with_minecraft.py /tmp/crown-codec.zip --server-jar /path/to/pinned.jar
blender -b --python-exit-code 1 --python art/render_thunderhead_split_crown.py -- \
  "$p" /tmp/crown.zip /path/to/stock-client.jar /tmp/thunderhead-crown-review
```
