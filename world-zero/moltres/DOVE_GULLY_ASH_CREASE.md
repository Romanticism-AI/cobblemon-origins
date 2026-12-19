# Dove Gully Ash Crease

Candidate encounter ground in the low western dry channel at
`(-1617,82,883)` between the two earlier Moltres starter hunts and
Cinderline Quarry. It binds a usable part of the continuous optional west
bank rather than adding scenery, a roadside berm, or another sign.
The north and south road ties sit 13 blocks above the ash floor. Relative
to the 1,857-edge Numel–Cinderline authored route, the tie points are at
edges 983 and 1,003. No species, NPC, resource, reward or spawn was assigned.

- 25 same-height feet cells with three blocks of clearance. Every one of
  the 625 columns nearby belongs to authored terrain, not a void-facing shelf.
- All 12 sampled horizontal player-eye rays hit authored rock at 4.50–20.21
  blocks. That is offline shelter evidence, not an aggression or rendered
  visibility test.
- Two nonoverlapping dry escapes back to the signed route: 36 steps to
  `(-1594,95,884)` and 46 to `(-1586,95,872)`. Each remains reciprocal
  with every non-landing stance on the other path excluded. These are
  decoded-voxel paths, not player or bot walks.
- The already-reviewed additive native bank stays exact. All 49 checked
  existing road comparisons retain their distances. No new block geometry
  beyond that bank is introduced by this site binding.

Rebuild the pinned sparse job using [the bank candidate](DOVE_GULLY_WEST_BANK.md).
This binding allows only the explicitly pinned 7995eb60 rehearsal host.

```sh
python -B world-zero/moltres/dove_gully_ash_crease.py \
  --host EXACT_7995EB60_PRIVATE_REHEARSAL_ZIP \
  --bank "$T/bank/dove-gully-bank-job.json" \
  --route "$B/ashford-corridor-proof.json" --out "$T/crease" \
  --server-jar PINNED_MOJANG_1_21_1_JAR
python -B -m unittest discover -s world-zero/moltres -p 'test_dove_gully_*.py' -v
```

Mojang 1.21.1's offline decoder read 154 chunks, 338 sections and 232,931
dry blocks in the candidate. No graphics, combat, server startup, spawn or
activation was tested. Leave the package dormant pending client-side review.

Block-color inspection from the floor reads as a continuous terrain cut,
but the approach view does not distinguish a hunt from the surrounding wash.
Keep this as a surveyed encounter candidate, not a promoted or visually
approved hunt.
