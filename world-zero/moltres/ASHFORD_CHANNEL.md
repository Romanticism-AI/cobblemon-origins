# Ashford Channel, dry Moltres corridor

This builds a complete terrain ribbon between the continental Emberwell Sanctuary and Cinderline Quarry approach candidates. It does not relocate any existing sanctuary, place a district, activate Moltres, or implement professions, NPCs or dungeon encounters. Both exact route inputs and the continental mask are externally authored, not outputs of this process.

The approach drops from dark cooled strata beside an open ash fan; the Redwash route already exists and is used in place. Beyond it, Dove Gully cuts across inclined pale calcite/terracotta seams. A raised survey countershelf reveals the outwash and rejoins the main route; a separate shelf ends in a lookout. The west wind-cut narrows under one retained basalt rib before the graded return to Cinderline. Wet features and procedural trees do not belong in these dry-geometry archives. Land outside the authored ribbon is not built here.

## Reproduce

    python world-zero/moltres/ashford_channel.py \
      --mask /path/to/Continental-Masks.json.gz \
      --redwash /path/to/Redwash-Quarry-Sparse-Job.json \
      --proof /path/to/Redwash-Quarry-Seam-Proof.json \
      --output-dir /new/path/ashford

This emits 12 per-band sparse job inputs and ashford-corridor-proof.json. Use the same mask with world-zero/sparse_world.py for each job, with a distinct output folder and a distinct archive name when packaging several jobs. The old Redwash job is separate and remains unchanged. Annex files and terrain are never merged into a rectangular fill or opportunistically generated.

The builder validates source hashes, existing cardinal route, adjacent old-to-new ramps, disjoint ownership by column, floor and head clearance, legal steps, true voxel connectivity with separate forward and reverse searches, and each job's bounds and block allowlist. The proof records the verified route, optional branch, physical joins and figures. Connectivity is offline geometry evidence, not client-tested traversal. Future review should check route readability, encounter coverage, gameplay at Cinderline and vista composition over a complete surrounding world.
