# Candidate ritual contacts: Whiteout and Thunderhead

These are **new proposals for review**. Neither original capstone signed
an egg location. Existing control inlays, the weather record, the
Frost-Vigil Wing and the Split Crown are not egg altars. Each reviewed
proposal is separate and unmounted, layers only on its exact prior visual
geometry, and creates an inert place to look. Do not mount or interpret
this source as ritual, boss, player or ownership approval.

- **Frost Offering Niche / Whiteout Roost.** A small three-depth recess
  along the Crown Perch west wall, with worn stone lips and a layered
  calcite/packed-ice basin. The blue-ice proposal contact is
  `(-614,163,-2253)`, separate from the opposite wall's older artwork
  and the signed southern escape. Proposed native standing seats are
  `(-611,162,-2254)` and `(-611,162,-2252)`. Both are 7 dry edges from
  Crown Perch without touching the other seat. With the main route
  blocked, they can retreat independently to the old trail in 199
  and 201 steps. Original closed-front chamber distances: 111/148/196.
- **Storm Votive Drum / Thunderhead Array.** An open-sky curved stone
  base toward the northern shoulder, dark basalt bearings and a broad
  copper strike plate at `(1916,139,-927)`. The southern weather record,
  guardian room and operating controls stay unchanged. Proposed seats
  `(1915,138,-924)` and `(1917,138,-924)` can each reach the site in
  8 and 10 dry steps from the guardian marker without the other seat.
  They escape the sealed primary route in 62 and 60 steps to the old
  road; the original guardian exit is still 66 steps.

Each dry pad preserves its original floor and head space. Every one of
27 sampled standing-eye rays per pad reaches the marked material first
within 4.25 blocks. That is static geometry, not an authenticated input.
The floor podiums intentionally replace 20 optional old stance
coordinates with 14 new ones at Whiteout, and 23 with 23 at Thunderhead.
No old **solid block** or unaffected region packet is replaced. All
prior signed stations and path samples retain their distances; signed
paths also retain their reachability and distance with the front cut.
The prior two Whiteout Crosswind first-hit targets and compare pads, and
38 Thunderhead approach and inter-control first-hit samples, remain
unchanged. There are no new guardians, mobs, egg blocks, ingame signs,
ownership rules, rewards or interactions.

Four tests (two site cases each) include a physically obstructing voxel,
a wrong proposal target material and an attempted authored floor
replacement. Byte-identical rebuilds. Official Minecraft 1.21.1 offline
readback: Whiteout 99 chunks/201 sections/95,317 blocks; Thunderhead
37 chunks/74 sections/40,811 blocks. Matched stock textures and exact
standing positions in the optional scene tool do not reproduce
Minecraft's in-game lighting.
The updated Whiteout screen backs the small basin with solid masonry
rather than its previous black opening. The Thunderhead approach shows the
low strike plate apart from the original rods, though the positions still
look deliberately small; art review remains open.

### Exact local review

From `world-zero/`, use the exact late V1 archive, proof/job sources, and
standalone prior sculpture ZIPs already in review:

```sh
b=/path/to/exact-inputs
h="$b/ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip"
m="$b/terrain/continent/Continental-Masks.json.gz"
w="$b/terrain/dungeons/whiteout"
t="$b/terrain/dungeons/thunderhead"
python3 -B continental/capstone_altar_proposals.py whiteout "$h" \
  /tmp/whiteout-frost-vigil-wing.zip "$w/Whiteout-Roost-L10-Proof.json" "$m" /tmp/frost-niche.zip \
  --job "$w/whiteout_l10a.json" --job "$w/whiteout_l10b.json" --codec /tmp/frost-niche-codec.zip
python3 -B continental/capstone_altar_proposals.py thunderhead "$h" \
  /tmp/thunderhead-split-crown-v3.zip "$t/Thunderhead-Array-L10-Proof.json" "$m" /tmp/storm-drum.zip \
  --job "$t/Thunderhead-Array-L10-Sparse-Job.json" --codec /tmp/storm-drum-codec.zip
CAPSTONE_ALTAR_INPUTS="$b" CAPSTONE_ALTAR_ARTIFACTS=/tmp python3 -B -m unittest discover \
  -s continental -p test_capstone_altar_proposals.py
python3 -B qa/verify_anvil_with_minecraft.py /tmp/frost-niche-codec.zip --server-jar /path/to/pinned.jar
python3 -B qa/verify_anvil_with_minecraft.py /tmp/storm-drum-codec.zip --server-jar /path/to/pinned.jar
blender -b --python-exit-code 1 --python art/render_capstone_altar_proposals.py -- \
  whiteout /tmp/whiteout-frost-vigil-wing.zip /tmp/frost-niche.zip /path/to/stock.jar /tmp/frost-niche-review
```

The geometries only become prospective inputs for a future independently
approved native observer. Secure runtime authority would still require a
verified native guardian victory, two distinct approved players, active
eligibility, faction ownership proof, genuine consent, and the separate
return and reward fences.
