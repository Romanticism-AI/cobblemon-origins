# Ember Scrape, starter hunt pocket on Ashford Channel

A low, dry bench beside the authored Moltres approach. Blackstone fins shelter a dust hollow; a worn red terracotta runnel exposes its basin. Pale calcite sits in the strata instead of a floating quest prop. The old ridge road remains the through route for someone skipping the hunt; the low bench opens at two separate parts of the same road rather than ending at a single narrow entrance. The south ledge offers a place to regroup, not immunity or a respawn point. There are no flames, fluids, loose sand, spawn commands, forced fights, reward claims or realm selection.

    python world-zero/moltres/ashford_ember_scrape.py \
      --mask /path/to/Continental-Masks.json.gz \
      --ashford /path/to/exact/Ashford-job-output \
      --output-dir /new/path/ember-scrape

The builder validates the pinned twelve Ashford jobs and exact realm mask, keeps every old column unchanged, and places new dry voxels only on Moltres-owned cells. It emits one small sparse job and a proof JSON. Independent terrain navigation verifies each retreat and its reverse while the other route is artificially blocked in the offline test. Every candidate habitat pad and the quiet ledge require a solid 3×3 dry floor and three clear vertical blocks. Both candidate habitat pads can connect to both existing-road exits. The source specifies two candidate geometry positions only; spawn species, persistence, behavior and loot are not authorized by placement.

Use the existing sparse compiler or offline Anvil utility if needed for isolated inspection. Do not install to a user save or count these facts as a live session.

## Landmarks in the native terrain review

The western path has a blackstone kiln chimney with an ochre collar. On the
east, two uneven white-banded survey beacons mark the other way back to the
road. Their lights are visible from multiple physically verified positions
on the matching route. The quiet ledge is unchanged and is still a place to
regroup, not a third exit.

These fixtures are a separate sparse addition in the offline native region
export. It accepts only the exact existing hunt and route receipts and only
claims empty Moltres columns, checking that no marker creates a new walking
connection. The original hunt geometry, routes, field signs, resource nodes
and encounters are untouched. Source verification is not a client visual or
gameplay test.

## Optional eastern shale bench

The original two exact habitat candidates double as Field Signs observation
stances. This optional terrain-only candidate at `(-1000, 91, 629)` creates
a separate dry 3×3 bench at the foot of the existing east blackstone shoulder.
Four supported tuff, basalt and blackstone pieces occupy only air in an
L-shaped seam. The original runnel, terrain, light markers, and signed paths
remain unchanged. Every square of the 3×3 is over four horizontal blocks from
both observation stances. The two original road joins remain reachable in
both directions with the other lane locally blocked. This is habitat
geometry inspired by Numel, not an encounter or spawn location assignment.

```sh
python3 world-zero/moltres/ember_scrape_shale_bench.py \
  --archive EXACT_HOSTED_865E_REHEARSAL_ZIP \
  --job Ashford-Ember-Scrape-Sparse-Job.json \
  --proof Ashford-Ember-Scrape-Proof.json \
  --output NEW_EMPTY_PATH --server-jar PINNED_MOJANG_1_21_1_JAR --java JAVA_21
```

The exporter publishes a candidate one-region Anvil ZIP only after Mojang's
offline decoder succeeds. One chunk changes; every other native chunk packet
and the original timestamp table are preserved. No installation is performed.
Discard this optional output to leave the source unchanged. A later release
still needs separately reviewed real client visuals and encounter behavior.

### Native dry-route check

With the exact terrain ZIP and its published proof, a separate disposable
Vanilla 1.21.1 fixture tests both outward and return trips as a level-one
Moltres Adventure profile:

```sh
bash world-zero/qa/gameplay/test_ashford_shale_bench.sh \
  EXACT_HOSTED_865E_REHEARSAL_ZIP Ashford-Shale-Bench-Geometry.zip \
  Ashford-Shale-Bench-Proof.json NEW_NATIVE_REPORT.json \
  PINNED_MOJANG_1_21_1_JAR --accept-eula-for-this-fixture
```

Only the initial bench position is placed by the operator; the rest uses
ordinary movement across actual loaded footing and clearances. This verifies
route traversal, not player discoverability, visual quality, wild Pokémon,
or authentication. No other lane is physically blocked during this check;
the blocked-lane claims refer to the independent offline voxel graph.
