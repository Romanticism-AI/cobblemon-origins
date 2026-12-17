# Kilnward Switchbacks, dry summit leg

This authored corridor joins Blackglass Hoist at the reachable outer lip of the previous dry terrain and climbs through the Clinker Bowl, a basalt saddle and broken kiln ribs to the Ashen Crown approach. The windward shelf is a loop that rejoins the main path. The Crown overlook is a separate spur; other playable content and the summit dungeon interior are not included. Pale survey and dark obsidian faces label decisions without hidden ore rewards. No fluids, gravity blocks, heated hazards or moving mechanisms are emitted. The private addon does not relocate the existing Blackglass structure or enable realm selection.

    python world-zero/moltres/kilnward_switchbacks.py \
      --mask /path/to/Continental-Masks.json.gz \
      --quarry /path/to/quarry-drifts/output \
      --output-dir /new/path/kilnward

This requires the exact sixteen Quarry Drifts jobs (the proof file is not hashed). The output is eighteen sparse inputs plus kilnward-proof.json. Use the same mask and a distinct output/archive name per job when preparing native packs through sparse_world.py. For a full bidirectional offline traverse across the existing Redwash, Ashford, Quarry and Kilnward job cells, add both `--ashford /path/to/ashford-job-folder` and `--redwash /path/to/Redwash-Quarry-Sparse-Job.json`. That pass independently checks that no input/output legs overlap in horizontal ownership or contain a liquid/non-allowlisted material.

Forward and reverse searches check actual floor, two blocks of headspace and legal step heights on the common collidable voxel model, not simply membership in the proposed route. It is terrain verification, not an installed save or client playtest. Adjacent unbuilt landscape remains unverified. Existing regional encounters, safe respawn, production geography and permissions stay unchanged.
