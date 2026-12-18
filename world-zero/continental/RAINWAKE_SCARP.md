# Rainwake Scarp (private late Zapdos geometry)

An optional level 7–9 side valley branching west from the existing
Fulgar–Thunderhead route. A lower rain-shadow swale holds native moss in
trapped soil; the exposed upper crest is bare layered basalt. The
incomplete Rainwake Gauge is a small grounded split windbreak and former
copper-and-pale-stone index, not a gateway, building-sized ruin, loot
node, or live barometer. No water-dependent reeds are claimed.

The original 9-field terrain is pinned to dcc93f93… and left untouched.
Rainwake touches only r.4.-1.mca and expressly checks the unchanged
Leegrass, Splitreed and Gustbreak region hashes. Neither old occupied
columns nor prior signed contacts change. The north/south road anchors
are (2430,120,-310) and (2447,118,-215); they join the signed original
corridor by 16 and 21 normal dry steps respectively. The old shortest
road span stays 117 steps. New signed approach spurs are 28 and 32
steps, the sheltered route 140 and the exposed rim 262: full-clearance
geometry verified in both directions. The tapered east toes intentionally
narrow the open lee cut without inventing a third bridge to old terrain.

The final optional native Anvil adds 11,704 top columns (11,695 on a
connected dry surface), 81,955 blocks, with 28 grounded weatherwork
voxels and 143 literal unchanged chunks. Both exact signed first-hit
rays are proved from offline Anvil player height. The pack is only a
terrain delta, with no gameplay, atlas default, items or permissions.

From the repository root, supply the three exact local input artifacts:

```sh
python world-zero/continental/rainwake_scarp.py \
  Nine-Fields-Terrain.zip Continental-Masks.json.gz \
  Fulgar-Thunderhead-Approach-Proof.json unused-rainwake-output
```

With an authorized pinned Java 21 runner and official 1.21.1 bundle,
validate the sole region without booting a game:

```sh
TMPDIR=/path/to/dedicated/rainwake-tmp python world-zero/qa/verify_anvil_with_minecraft.py \
  unused-rainwake-output/Rainwake-Scarp-Anvil-Audit.zip \
  --java /path/to/java21 --server-jar /path/to/pinned-1.21.1.jar
```

Expected native region SHA:
`03670914fa08d6925c96308a75b5b24e889712522c2a664e5aec5a91cf0c332d`.
Expected deterministic private ZIP:
`54ed363b7de42e0a3f402229bce608292a0ba8225a6b45e22f3846a47e6cb2cc`.

### Private Vanilla traversal mode

The separately pinned opt-in runner stages the exact reviewed-six Vanilla
dry fixture plus only the nine replaced region members from the reviewed
ten-field geometry. The other 33 remain byte-identical. It independently
checks the real old road leaves, three headroom blocks on signed feet and
two first-hit eye poses. Each signed eye aim was tested offline from nine
offsets across its exact foot column before permitting this mode. Runtime
validation is a distinct later step.

The planned 237-edge outward leg walks the sheltered swale to the old
south road. The 359-edge return takes the separate high crest back to the
original north road. Only a disclosed initial placement on the original
north route is permitted, and no progression, rewards, admin interaction
or correction is allowed during the route. The lower moss and upper copper
must both be actual first hits from their signed native stances and must
fail a deliberate turn-away. This is not a full campaign journey or an
authenticated Cobblemon client.

```sh
ORIGINS_RAINWAKE_DRY=1 TMPDIR="$DEDICATED_TEMP" \
  world-zero/qa/gameplay/test_rainwake_walk.sh "$SIX_DRY" "$TEN_GEOMETRY" \
    "$TEN_COMPOSITION_JSON" "$RAINWAKE_OVERLAY" "$NEW_REPORT" --accept-eula-for-this-fixture
```

Dry preflight exits before EULA acceptance or game startup. Only for a
separately approved game slot, remove `ORIGINS_RAINWAKE_DRY` and use the
same pinned invocation.

### Exact Vanilla native result

One closed local rehearsal passed with exact ten-field terrain. The
ordinary Zapdos Rogue walked 237 grounded swale edges to the original
south road and returned 359 edges over the independent basalt rim.
Both original road ties were confirmed in both directions. There were
12/32 jumps and zero forced movement after a single disclosed old-road
setup. Profile and XP stayed unchanged; optional gates remained off and
the shared entry gates closed after logout.

Server-acknowledged natural camera rotations and actual standing-eye
first-collision rays hit the exact low moss at `(2394,115,-265)` and
upper copper at `(2340,145,-264)`. Turning away missed both intended
targets. The runtime saved all dimensions, stopped with exit zero, and
the disposable fixture was removed.

- Native receipt SHA-256: `80729bd9c5a8a3ddeef1e7957b1b5de6ded695625c3d1f3512ef6500f6aec0c7`
- Native console SHA-256: `e756c2a33e974652f7dfd6bf50e06ffd1dfa118cfdc505e83cbc0905c802ca31`

This is a local Vanilla route and orientation proof, not client graphics,
authenticated Cobblemon gameplay, production progression, or launch.
