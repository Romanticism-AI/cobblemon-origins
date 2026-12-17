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
