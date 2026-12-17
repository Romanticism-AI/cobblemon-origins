# Ember Scrape: alternate ground to review (not encounter placements)

These three dry benches are already within the hash-bound Ember Scrape
sparse terrain. They are not added to its official candidate list. The
map-only CLI checks the exact export against the native-decoder receipt,
the pinned local sparse job and the twelve underlying Ashford road jobs.
It verifies every voxel of each 3×3 footprint and its three blocks of
clearance, plus each cell's dry connection to the existing field junction.

Feet             | Observation | Old road | Existing paths | Copper | Junction steps
---------------- | ----------: | -------: | -------------: | -----: | -------------:
-1020 85 609      | 13 | 8  | 2  | 56 | 16
-1009 87 630      | 6  | 29 | 6  | 44 | 16
-999 91 628       | 8  | 27 | 11 | 46 | 24

Distances are the minimum Chebyshev horizontal distance over the whole
footprint, not a centre measurement. Existing paths include both reviewed
outbound roads, the shelter spur, and the quiet ledge; copper includes all
three known starter copper hosts and their stances. Compare the second and
third benches first if more buffer from the pocket's foot traffic is desired.
This is a read-only worksheet, not approval for a Pokémon, new profession
node, spawn, reward, AI behavior, gameplay observation, or terrain change.

    python world-zero/wildlife/audit_ember_alternate_stances.py \
      --evidence "$E" --geometry "$G/Geometry.zip" \
      --verification "$G/Region-Preview-Verification.json"
    ORIGINS_CANONICAL_ROOT="$E" ORIGINS_COUNTERPART_GEOMETRY="$G" \
      python world-zero/wildlife/test_audit_ember_alternate_stances.py
