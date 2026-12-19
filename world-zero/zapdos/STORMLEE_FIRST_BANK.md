# Stormlee: early western trail bank

Stormlee's existing first road is already continuous. The defect is the
unbuilt western slope visible from reachable trail-side ground about
101–142 dry moves from the sanctuary. The exact old terrain drops
sharply into empty space instead of supporting the levee and its shoulder.
This candidate joins a curved 58-row tuff, basalt and clay bank below
that rim rather than placing a detached shelf or hiding the horizon.

The pinned continental reservation includes the
Zapdos mask independently. This patch uses only the Zapdos-owned
columns of that exact file. It adds 1,069 new columns / 8,552 blocks;
1,031 columns can be reached from the Stormlee pad. None of the existing
columns change. All 200 checked starting-road stances and all 64 paired
checkpoint comparisons survive exactly. Nine of 12 down-west near-bank
test rays hit solid authored slope without missing columns; shallower
views can still run into unbuilt world. The tested hosted region changes
10 native packets, keeping 94 others byte-identical. Mojang's offline
1.21.1 reader accepted 104 chunks, 163 sections and 103,017 dry blocks.

Matched offline stock-texture views from three real former rims show
more coherent tuff/basalt beneath the camera, not an elevated roof or
new platform. They cover about 64–70% terrain in the frame rather than
7–21% before. This does not finish the distant horizon, approve the
world art, or prove native client rendering or traversal. No new
spawns, service or deployment.

```sh
python -B world-zero/zapdos/stormlee_first_bank.py \
  --source EXACT_7995EB60_PRIVATE_REHEARSAL_ZIP \
  --mask PINNED_CONTINENTAL_MASKS_JSON_GZ \
  --out NEW_PATH --server-jar PINNED_MOJANG_1_21_1_JAR
python -B -m unittest discover -s world-zero/zapdos -p test_stormlee_first_bank.py -v
```

## Traversal of the optional bank

A [native Vanilla walk](../qa/evidence/Stormlee-First-Bank-Walk-Vanilla.json)
then tested the same original region fingerprint on its pinned 865e
rehearsal. From one disclosed setup placement on the original rim, the
ordinary client crossed 55 exact steps onto the candidate bank and all 55
back, with no forced movement corrections. Native ground checks, unchanged
inventory/XP/profile, and all-dimension clean save passed. This does not
claim a walk from sanctuary spawn, native graphics, wildlife or activation.

    node world-zero/qa/gameplay/stormlee_first_bank_native.mjs EXACT_865e.zip EXACT_BANK.zip OFFICIAL_SERVER.jar REPORT.json --accept-eula-for-this-fixture

The runner uses the deterministic route bound to both original and
candidate region bytes, not a claim derived from an HTML image.
